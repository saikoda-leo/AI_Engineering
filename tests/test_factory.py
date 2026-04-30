from __future__ import annotations

import json
from pathlib import Path

import pytest

from domain.models import AnalysisReport, ContributorScore
from patterns.factory import ExporterFactory, JsonExporter, MarkdownExporter


def _sample_report() -> AnalysisReport:
    return AnalysisReport(
        owner="octocat",
        repo="hello-world",
        total_items=10,
        open_items=6,
        closed_items=4,
        top_contributors=[
            ContributorScore(username="alice", score=9.5, reason="balanced")
        ],
    )


def test_exporter_factory_create_json() -> None:
    exporter = ExporterFactory.create("json")
    assert isinstance(exporter, JsonExporter)


def test_exporter_factory_create_markdown_alias() -> None:
    exporter = ExporterFactory.create("md")
    assert isinstance(exporter, MarkdownExporter)


def test_exporter_factory_invalid_format_raises() -> None:
    with pytest.raises(ValueError):
        ExporterFactory.create("xml")


def test_json_exporter_writes_report(tmp_path: Path) -> None:
    output = tmp_path / "report.json"
    JsonExporter().export(_sample_report(), output)

    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["owner"] == "octocat"
    assert payload["top_contributors"][0]["username"] == "alice"


def test_markdown_exporter_writes_report(tmp_path: Path) -> None:
    output = tmp_path / "report.md"
    MarkdownExporter().export(_sample_report(), output)

    content = output.read_text(encoding="utf-8")
    assert "# Repo analysis: octocat/hello-world" in content
    assert "1. alice - score 9.5 (balanced)" in content
