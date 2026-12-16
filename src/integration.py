"""End-to-end orchestration for the storyboard workflow."""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from typing import Any, Callable

from pydantic import ValidationError

from .evidence import EvidenceWriteError, EvidenceWriter, sanitize_error_message
from .error_formatting import format_validation_error
from .input_validation import InputData, load_input_file
from .llm_transform import LLMTransformError, generate_storyboard
from .notion_client import NotionClient, NotionClientError
from .output_validation import (
    OutputValidationError,
    StoryboardResponse,
    build_final_output,
    validate_llm_response,
)


class IntegrationError(Exception):
    """Raised when an integration stage cannot complete."""


InputLoader = Callable[[str | Path], InputData]
ClientFactory = Callable[[], NotionClient]
StoryboardGenerator = Callable[[InputData], StoryboardResponse]
ProgressReporter = Callable[[str], None]


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _validate_destination_response(response: Any) -> str:
    """Confirm that Notion returned a created page with a usable page ID."""

    if not isinstance(response, dict):
        raise IntegrationError("Destination returned an unexpected response format")
    if response.get("object") != "page":
        raise IntegrationError("Destination response did not confirm page creation")

    page_id = response.get("id")
    if not isinstance(page_id, str) or not page_id.strip():
        raise IntegrationError("Destination response did not contain a valid page ID")
    return page_id


def _record_failure(
    evidence: EvidenceWriter | None,
    *,
    project_id: str | None,
    started_at: str,
    last_completed_stage: str,
    error: Exception,
    llm_started: bool,
    llm_state: str,
    destination_confirmed: bool,
    metrics: dict[str, Any],
    workflow_started_at: float,
) -> None:
    """Save failure evidence without hiding the original workflow error."""

    if evidence is None:
        return

    try:
        if llm_started and not evidence.has_file("03_llm_response.json"):
            limitations = {
                "request_not_prepared": "The LLM request was not prepared or sent, so no response exists.",
                "request_prepared": "The LLM request was prepared but the API call was not attempted.",
                "api_call_attempted": "The API call was attempted, but the SDK did not expose response content.",
                "response_received": "A response was received, but response content was unavailable.",
                "response_content_unavailable": "A response was received, but response content was unavailable.",
            }
            evidence.write_json(
                "03_llm_response.json",
                {
                    "available": False,
                    "limitation": limitations.get(llm_state, "Response content was unavailable."),
                    "request_state": llm_state,
                },
            )
        metrics["total_workflow_duration_seconds"] = perf_counter() - workflow_started_at
        summary_error = sanitize_error_message(error)
        if destination_confirmed:
            summary_error = (
                "Notion page creation was confirmed, but evidence collection failed: "
                f"{summary_error}"
            )
        evidence.write_summary(
            status="failed",
            project_id=project_id,
            started_at=started_at,
            last_completed_stage=last_completed_stage,
            request_state=llm_state,
            error=summary_error,
            metrics=metrics,
        )
    except EvidenceWriteError as evidence_error:
        prefix = (
            "Notion page creation was confirmed; evidence collection also failed: "
            if destination_confirmed
            else ""
        )
        raise IntegrationError(
            f"{prefix}{sanitize_error_message(error)}; additionally, "
            f"evidence writing failed: {sanitize_error_message(evidence_error)}"
        ) from evidence_error


def run_integration(
    input_path: str | Path,
    *,
    notion_client_factory: ClientFactory = NotionClient,
    storyboard_generator: StoryboardGenerator = generate_storyboard,
    input_loader: InputLoader = load_input_file,
    progress: ProgressReporter = print,
    evidence_root: str | Path = "evidence/runs",
) -> dict[str, Any]:
    """Run the workflow and return the confirmed Notion response."""

    started_at = _timestamp()
    evidence: EvidenceWriter | None = None
    project_id: str | None = None
    last_completed_stage = "none"
    llm_started = False
    llm_state = "request_not_prepared"
    destination_confirmed = False
    metrics: dict[str, Any] = {
        "requested_model": None,
        "actual_returned_model": None,
        "input_tokens": None,
        "output_tokens": None,
        "total_tokens": None,
        "openai_call_duration_seconds": None,
        "notion_duplicate_check_duration_seconds": None,
        "notion_delivery_duration_seconds": None,
        "total_workflow_duration_seconds": None,
    }
    workflow_started_at = perf_counter()

    try:
        progress("Stage 1/6: loading and validating input")
        try:
            input_data = input_loader(input_path)
        except (
            FileNotFoundError,
            json.JSONDecodeError,
            UnicodeDecodeError,
            OSError,
            ValidationError,
        ) as error:
            evidence = EvidenceWriter(None, evidence_root)
            if isinstance(error, ValidationError):
                detail = format_validation_error(error)
            elif isinstance(error, json.JSONDecodeError):
                detail = f"Malformed JSON at line {error.lineno}, column {error.colno}"
            elif isinstance(error, UnicodeDecodeError):
                detail = "Input file is not valid UTF-8"
            else:
                detail = type(error).__name__
            raise IntegrationError(f"Input validation failed: {detail}") from error

        project_id = input_data.creative_brief.project_id
        evidence = EvidenceWriter(project_id, evidence_root)
        evidence.write_json("01_input.json", input_data.model_dump(mode="json"))
        last_completed_stage = "input_validation"

        progress("Stage 2/6: initializing Notion client")
        try:
            notion_client = notion_client_factory()
        except NotionClientError as error:
            raise IntegrationError(f"Notion client initialization failed: {error}") from error

        progress(f"Stage 3/6: checking project_id '{project_id}' for duplicates")
        duplicate_check_started_at = perf_counter()
        try:
            if notion_client.project_exists(project_id):
                raise IntegrationError(
                    f"Duplicate assignment rejected: project_id '{project_id}' already exists"
                )
        except NotionClientError as error:
            raise IntegrationError(f"Early duplicate check failed: {error}") from error
        finally:
            metrics["notion_duplicate_check_duration_seconds"] = (
                perf_counter() - duplicate_check_started_at
            )
        last_completed_stage = "early_duplicate_check"

        progress("Stage 4/6: generating and validating storyboard")
        llm_started = True

        def save_llm_request(request: dict[str, Any]) -> None:
            metrics["requested_model"] = request.get("model")
            evidence.write_json("02_llm_request.json", request)

        def save_llm_response(response: dict[str, Any]) -> None:
            evidence.write_json("03_llm_response.json", response)

        def save_llm_state(state: str) -> None:
            nonlocal llm_state
            llm_state = state

        def save_llm_metrics(llm_metrics: dict[str, Any]) -> None:
            metrics.update(llm_metrics)

        if storyboard_generator is generate_storyboard:
            response = generate_storyboard(
                input_data,
                on_request=save_llm_request,
                on_response=save_llm_response,
                on_state=save_llm_state,
                on_metrics=save_llm_metrics,
            )
        else:
            response = storyboard_generator(input_data)

        validated_response = validate_llm_response(response.model_dump(), input_data)
        last_completed_stage = "llm_response_validation"

        if validated_response.status == "insufficient_information":
            warnings = "; ".join(validated_response.warnings)
            progress(f"Storyboard was not sufficient: {warnings}")
            raise IntegrationError(
                "LLM returned insufficient_information; no Notion page was created"
            )

        progress("Stage 5/6: constructing and delivering final draft record")
        final_record = build_final_output(validated_response, input_data)
        evidence.write_json("04_output_record.json", final_record.model_dump(mode="json"))
        last_completed_stage = "final_output_validation"

        delivery_started_at = perf_counter()
        try:
            destination_response = notion_client.create_storyboard(
                final_record.model_dump(mode="json")
            )
        except NotionClientError as error:
            raise IntegrationError(f"Notion delivery failed: {error}") from error
        finally:
            metrics["notion_delivery_duration_seconds"] = (
                perf_counter() - delivery_started_at
            )

        try:
            page_id = _validate_destination_response(destination_response)
        except IntegrationError:
            # Preserve an unexpected response when the evidence write itself works.
            evidence.write_notion_response(destination_response)
            raise
        destination_confirmed = True
        last_completed_stage = "destination_confirmed"
        evidence.write_notion_response(destination_response)

        progress("Stage 6/6: confirming destination response")
        last_completed_stage = "notion_delivery"
        metrics["total_workflow_duration_seconds"] = perf_counter() - workflow_started_at
        evidence.write_summary(
            status="success",
            project_id=project_id,
            started_at=started_at,
            last_completed_stage=last_completed_stage,
            request_state=llm_state,
            metrics=metrics,
        )
        progress("Storyboard delivered successfully.")
        return destination_response
    except (IntegrationError, LLMTransformError, OutputValidationError, ValidationError) as error:
        _record_failure(
            evidence,
            project_id=project_id,
            started_at=started_at,
            last_completed_stage=last_completed_stage,
            error=error,
            llm_started=llm_started,
            llm_state=llm_state,
            destination_confirmed=destination_confirmed,
            metrics=metrics,
            workflow_started_at=workflow_started_at,
        )
        if isinstance(error, IntegrationError):
            raise IntegrationError(sanitize_error_message(error)) from error
        raise IntegrationError(sanitize_error_message(error)) from error
    except EvidenceWriteError as error:
        _record_failure(
            evidence,
            project_id=project_id,
            started_at=started_at,
            last_completed_stage=last_completed_stage,
            error=error,
            llm_started=llm_started,
            llm_state=llm_state,
            destination_confirmed=destination_confirmed,
            metrics=metrics,
            workflow_started_at=workflow_started_at,
        )
        if destination_confirmed:
            message = (
                "Notion page creation was confirmed, but evidence collection failed: "
                f"{sanitize_error_message(error)}"
            )
        else:
            message = f"Evidence writing failed: {sanitize_error_message(error)}"
        raise IntegrationError(message) from error


def main() -> int:
    """Run the integration from a local input JSON path."""

    parser = argparse.ArgumentParser(description="Run the storyboard integration workflow.")
    parser.add_argument("input_file", help="Path to the input JSON file")
    args = parser.parse_args()

    try:
        run_integration(args.input_file)
    except IntegrationError as error:
        print(f"Integration failed: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
