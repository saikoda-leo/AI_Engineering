from __future__ import annotations

import json
import logging
from pathlib import Path

from core.logging_config import JsonFormatter, configure_logging
from patterns.observer import FileAuditObserver, Observer, Subject


class InMemoryObserver(Observer):
    def __init__(self) -> None:
        self.events: list[tuple[str, dict]] = []

    def update(self, event_name: str, payload: dict) -> None:
        self.events.append((event_name, payload))


def test_subject_attach_notify_detach() -> None:
    subject = Subject()
    observer = InMemoryObserver()
    subject.attach(observer)
    subject.notify("hello", {"k": "v"})
    subject.detach(observer)

    assert observer.events == [("hello", {"k": "v"})]


def test_json_formatter_includes_extra_fields() -> None:
    formatter = JsonFormatter()
    record = logging.LogRecord(
        name="repo_analyzer",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="runtime event",
        args=(),
        exc_info=None,
    )
    record.event = "analysis_started"
    record.owner = "psf"
    record.repo = "requests"
    record.total_items = 42

    payload = json.loads(formatter.format(record))
    assert payload["event"] == "analysis_started"
    assert payload["owner"] == "psf"
    assert payload["repo"] == "requests"
    assert payload["total_items"] == 42


def test_file_audit_observer_writes_structured_log(tmp_path: Path) -> None:
    log_path = tmp_path / "app.log"
    logger = configure_logging(log_path)
    observer = FileAuditObserver(logger=logger)
    observer.update("analysis_completed", {"owner": "a", "repo": "b", "total_items": 2})

    content = log_path.read_text(encoding="utf-8").strip()
    payload = json.loads(content)
    assert payload["event"] == "analysis_completed"
    assert payload["owner"] == "a"
    assert payload["repo"] == "b"
