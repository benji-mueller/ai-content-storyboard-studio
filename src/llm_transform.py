"""Prepare and execute the single storyboard transformation."""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APIError,
    APIResponseValidationError,
    APITimeoutError,
    ContentFilterFinishReasonError,
    LengthFinishReasonError,
    OpenAI,
    OpenAIError,
)
from pydantic import ValidationError

from .input_validation import InputData, load_input_file
from .output_validation import (
    OutputValidationError,
    StoryboardResponse,
    validate_llm_response,
)


REQUEST_TIMEOUT_SECONDS = 60.0
DEFAULT_PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "storyboard_system_prompt.txt"


class LLMTransformError(Exception):
    """Raised when the storyboard transformation cannot produce valid output."""


def load_system_prompt(prompt_path: str | Path = DEFAULT_PROMPT_PATH) -> str:
    """Load the approved system prompt from a local text file."""

    path = Path(prompt_path)
    try:
        prompt = path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise LLMTransformError(f"System prompt file not found: {path}") from error
    except OSError as error:
        raise LLMTransformError(f"Could not read system prompt {path}: {error}") from error

    if not prompt.strip():
        raise LLMTransformError(f"System prompt is empty: {path}")
    return prompt


def build_request_messages(input_data: InputData, system_prompt: str) -> list[dict[str, str]]:
    """Build the minimal system and user messages allowed by contract v0.2."""

    brief = input_data.creative_brief
    source = input_data.source
    user_context: dict[str, Any] = {
        "source_title": source.source_title,
        "source_content": source.source_content,
        "topic": brief.topic,
        "target_audience": brief.target_audience,
        "learning_objective": brief.learning_objective,
        "content_format": brief.content_format,
        "duration_seconds": brief.duration_seconds,
        "language": brief.language,
    }

    optional_fields = {
        "tone": brief.tone,
        "visual_style": brief.visual_style,
        "additional_instructions": brief.additional_instructions,
    }
    user_context.update(
        {field_name: value for field_name, value in optional_fields.items() if value is not None}
    )

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": json.dumps(user_context, ensure_ascii=False)},
    ]


def prepare_request(input_data: InputData, model: str | None = None) -> dict[str, Any]:
    """Prepare a request representation for live execution or dry-run display."""

    selected_model = model or os.getenv("OPENAI_MODEL")
    if not selected_model:
        raise LLMTransformError("Missing required configuration: OPENAI_MODEL")

    system_prompt = load_system_prompt()
    return {
        "model": selected_model,
        "messages": build_request_messages(input_data, system_prompt),
        "response_format": StoryboardResponse,
    }


def _display_request(request: dict[str, Any]) -> dict[str, Any]:
    """Convert the prepared request into JSON-safe dry-run output."""

    return {
        "model": request["model"],
        "messages": request["messages"],
        "response_format": "StoryboardResponse",
    }


def _required_configuration() -> tuple[str, str]:
    # The default override=False preserves any environment variables already set.
    load_dotenv(override=False)
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL")
    missing = []
    if not api_key:
        missing.append("OPENAI_API_KEY")
    if not model:
        missing.append("OPENAI_MODEL")
    if missing:
        raise LLMTransformError("Missing required configuration: " + ", ".join(missing))
    return api_key, model


def _safe_api_error_message(error: APIError) -> str:
    """Return an API error message without exposing response bodies or headers."""

    status_code = getattr(error, "status_code", None)
    if isinstance(status_code, int):
        return f"OpenAI request failed (HTTP {status_code})"
    return "OpenAI request failed"


def generate_storyboard(input_data: InputData) -> StoryboardResponse:
    """Make one structured OpenAI request and validate its contextual result."""

    api_key, model = _required_configuration()
    request = prepare_request(input_data, model=model)

    try:
        client = OpenAI(
            api_key=api_key,
            max_retries=0,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        completion = client.chat.completions.parse(
            model=request["model"],
            messages=request["messages"],
            response_format=StoryboardResponse,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
    except APITimeoutError as error:
        raise LLMTransformError("OpenAI request timed out") from error
    except APIConnectionError as error:
        raise LLMTransformError("Could not connect to OpenAI") from error
    except ContentFilterFinishReasonError as error:
        raise LLMTransformError("OpenAI stopped the response because of content filtering") from error
    except LengthFinishReasonError as error:
        raise LLMTransformError("OpenAI response was incomplete because it reached its length limit") from error
    except APIResponseValidationError as error:
        raise LLMTransformError("OpenAI returned a response that could not be parsed") from error
    except ValidationError as error:
        raise LLMTransformError("OpenAI returned structured output that could not be parsed") from error
    except APIError as error:
        raise LLMTransformError(_safe_api_error_message(error)) from error
    except OpenAIError as error:
        raise LLMTransformError("OpenAI request failed") from error

    if not completion.choices:
        raise LLMTransformError("OpenAI returned no choices")

    choice = completion.choices[0]
    if choice.finish_reason == "length":
        raise LLMTransformError("OpenAI response was incomplete because it reached its length limit")
    if choice.finish_reason == "content_filter":
        raise LLMTransformError("OpenAI stopped the response because of content filtering")

    message = choice.message
    refusal = getattr(message, "refusal", None)
    if refusal:
        raise LLMTransformError("OpenAI refused to provide a storyboard response")

    parsed_response = getattr(message, "parsed", None)
    if parsed_response is None:
        raise LLMTransformError("OpenAI returned no structured storyboard output")
    if not isinstance(parsed_response, StoryboardResponse):
        raise LLMTransformError("OpenAI returned an unexpected structured response type")

    try:
        return validate_llm_response(parsed_response.model_dump(), input_data)
    except (OutputValidationError, ValidationError) as error:
        raise LLMTransformError(f"Contextual storyboard validation failed:\n{error}") from error


def main() -> int:
    """Validate local input and either show or execute the LLM request."""

    parser = argparse.ArgumentParser(description="Generate a structured storyboard with OpenAI.")
    parser.add_argument("input_file", help="Path to the input JSON file")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Display the prepared request without reading the API key or calling OpenAI",
    )
    args = parser.parse_args()

    try:
        input_data = load_input_file(args.input_file)
        if args.dry_run:
            model = os.getenv("OPENAI_MODEL") or "<OPENAI_MODEL not set>"
            request = prepare_request(input_data, model=model)
            print(json.dumps(_display_request(request), indent=2, ensure_ascii=False))
            return 0

        response = generate_storyboard(input_data)
    except (LLMTransformError, ValidationError, json.JSONDecodeError, OSError) as error:
        print(f"LLM transformation failed: {error}", file=sys.stderr)
        return 1

    print(response.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
