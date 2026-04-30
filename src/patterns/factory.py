from __future__ import annotations

import json
from abc import ABC, abstractmethod
from pathlib import Path

from domain.models import AnalysisReport


class ReportExporter(ABC):
    @abstractmethod
    def export(self, report: AnalysisReport, output_path: Path) -> Path:
        raise NotImplementedError


class JsonExporter(ReportExporter):
    def export(self, report: AnalysisReport, output_path: Path) -> Path:
        payload = {
            "owner": report.owner,
            "repo": report.repo,
            "total_items": report.total_items,
            "open_items": report.open_items,
            "closed_items": report.closed_items,
            "top_contributors": [
                {"username": c.username, "score": c.score, "reason": c.reason}
                for c in report.top_contributors
            ],
        }
        output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return output_path


class MarkdownExporter(ReportExporter):
    def export(self, report: AnalysisReport, output_path: Path) -> Path:
        lines = [
            f"# Repo analysis: {report.owner}/{report.repo}",
            "",
            f"- Total items: {report.total_items}",
            f"- Open items: {report.open_items}",
            f"- Closed items: {report.closed_items}",
            "",
            "## Top contributors",
        ]

        for idx, contributor in enumerate(report.top_contributors, start=1):
            lines.append(
                f"{idx}. {contributor.username} - score {contributor.score} ({contributor.reason})"
            )

        output_path.write_text("\n".join(lines), encoding="utf-8")
        return output_path


class ExporterFactory:
    @staticmethod
    def create(export_format: str) -> ReportExporter:
        normalized = export_format.lower().strip()
        if normalized == "json":
            return JsonExporter()
        if normalized in {"md", "markdown"}:
            return MarkdownExporter()
        raise ValueError(f"Unsupported export format: {export_format}")
