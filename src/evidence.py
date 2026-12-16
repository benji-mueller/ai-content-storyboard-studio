"""Write sanitized, per-run integration evidence."""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4


class EvidenceWriteError(Exception):
    """Raised when integration evidence cannot be written."""


def _safe_project_component(project_id: str | None) -> str:
    value = project_id or "unknown"
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._")
    return value[:80] or "unknown"


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _sanitize_notion_response(value: Any, key: str | None = None) -> Any:
    """Remove private Notion identifiers and URLs while preserving other data."""

    identifier_keys = {
        "id",
        "request_id",
        "data_source_id",
        "database_id",
        "public_url",
        "url",
    }
    if key in identifier_keys:
        if value is None:
            return None
        if key in {"url", "public_url"}:
            return (
                "<REDACTED_NOTION_URL>"
                if isinstance(value, str) and _is_private_notion_url(value)
                else value
            )
        return "<REDACTED_NOTION_IDENTIFIER>"
    if isinstance(value, dict):
        return {
            child_key: _sanitize_notion_response(child_value, child_key)
            for child_key, child_value in value.items()
        }
    if isinstance(value, list):
        return [_sanitize_notion_response(item, key) for item in value]
    if isinstance(value, str) and _is_private_notion_url(value):
        return "<REDACTED_NOTION_URL>"
    return value


def _is_private_notion_url(value: str) -> bool:
    return bool(
        re.match(
            r"^https?://(?:[^/]+\.)?(?:notion\.com|notion\.so|notion\.site)(?:/|$)",
            value,
            flags=re.IGNORECASE,
        )
    )


def sanitize_error_message(error: Exception) -> str:
    """Keep failure summaries useful without exposing secrets, IDs or local paths."""

    message = str(error)
    message = re.sub(r"Bearer\s+\S+", "Bearer <REDACTED>", message, flags=re.IGNORECASE)
    message = re.sub(r"\bsk-[A-Za-z0-9_-]+", "<REDACTED_API_KEY>", message)
    message = re.sub(
        r"\b(?:secret|ntn)_[A-Za-z0-9_-]+",
        "<REDACTED_NOTION_TOKEN>",
        message,
        flags=re.IGNORECASE,
    )
    message = re.sub(
        r"[A-Za-z]:\\[^\s]+|/(?:Users|private|tmp|var|home)/[^\s]+",
        "<REDACTED_PATH>",
        message,
    )
    message = re.sub(
        r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b",
        "<REDACTED_NOTION_IDENTIFIER>",
        message,
    )
    message = re.sub(r"https?://[^\s]+", "<REDACTED_URL>", message)
    return message


class EvidenceWriter:
    """Create one unique folder and write evidence files without overwriting."""

    def __init__(self, project_id: str | None, root: str | Path = "evidence/runs") -> None:
        root_path = Path(root)
        folder_name = (
            f"{_safe_project_component(project_id)}-"
            f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}-"
            f"{uuid4().hex[:8]}"
        )
        self.run_dir = root_path / folder_name
        try:
            self.run_dir.mkdir(parents=True, exist_ok=False)
        except OSError as error:
            raise EvidenceWriteError(
                f"Could not create evidence run folder {self.run_dir}: {error}"
            ) from error

    @property
    def run_path(self) -> str:
        return str(self.run_dir)

    def has_file(self, filename: str) -> bool:
        return (self.run_dir / filename).exists()

    def write_json(self, filename: str, value: Any) -> Path:
        """Write one JSON file using exclusive creation."""

        path = self.run_dir / filename
        try:
            with path.open("x", encoding="utf-8") as output_file:
                json.dump(value, output_file, indent=2, ensure_ascii=False, default=str)
                output_file.write("\n")
        except OSError as error:
            raise EvidenceWriteError(f"Could not write evidence file {path}: {error}") from error
        return path

    def write_notion_response(self, response: dict[str, Any]) -> Path:
        return self.write_json("05_notion_response.json", _sanitize_notion_response(response))

    def write_summary(
        self,
        *,
        status: str,
        project_id: str | None,
        started_at: str,
        last_completed_stage: str,
        request_state: str | None = None,
        metrics: dict[str, Any] | None = None,
        error: str | None = None,
    ) -> Path:
        summary = {
            "status": status,
            "project_id": project_id,
            "started_at": started_at,
            "finished_at": _timestamp(),
            "last_completed_stage": last_completed_stage,
        }
        if request_state is not None:
            summary["request_state"] = request_state
        if metrics is not None:
            summary["metrics"] = metrics
        if error:
            summary["error"] = error
        return self.write_json("06_run_summary.json", summary)
