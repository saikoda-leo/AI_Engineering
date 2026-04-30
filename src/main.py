from __future__ import annotations

import argparse
import os
from pathlib import Path

from clients.exceptions import ApiError, RateLimitError
from clients.github_client import GitHubIssueApiClient
from core.logging_config import configure_logging
from patterns.factory import ExporterFactory
from patterns.observer import ConsoleLoggerObserver, FileAuditObserver
from patterns.strategy import BalancedScoringStrategy, VelocityScoringStrategy
from repository.sqlite_repository import SQLiteIssueRepository
from services.analyzer_service import RepoAnalyzerService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="GitHub repo analyzer for Python practice."
    )
    parser.add_argument("--owner", required=True, help="GitHub owner, e.g. psf")
    parser.add_argument("--repo", required=True, help="GitHub repo, e.g. requests")
    parser.add_argument(
        "--limit", type=int, default=30, help="Number of issues to fetch"
    )
    parser.add_argument(
        "--strategy",
        choices=["balanced", "velocity"],
        default="balanced",
        help="Contributor scoring strategy",
    )
    parser.add_argument(
        "--format",
        choices=["json", "markdown", "md"],
        default="json",
        help="Output report format",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    logger = configure_logging(log_path=Path("logs/app.log"))

    token = os.getenv("GITHUB_TOKEN")
    client = GitHubIssueApiClient(token=token, max_retries=3, backoff_seconds=0.5)
    repository = SQLiteIssueRepository(db_path=Path("issues_cache.db"))

    strategy = (
        BalancedScoringStrategy()
        if args.strategy == "balanced"
        else VelocityScoringStrategy()
    )
    analyzer = RepoAnalyzerService(client, repository, strategy)
    analyzer.attach(ConsoleLoggerObserver())
    analyzer.attach(FileAuditObserver(logger=logger))

    try:
        report = analyzer.analyze(owner=args.owner, repo=args.repo, limit=args.limit)
        exporter = ExporterFactory.create(args.format)

        ext = "md" if args.format in {"md", "markdown"} else "json"
        output_path = Path(f"report_{args.owner}_{args.repo}.{ext}")
        exporter.export(report, output_path)
        logger.info(
            "report exported",
            extra={"event": "report_exported", "owner": args.owner, "repo": args.repo},
        )
        print(f"Done. Report written to: {output_path.resolve()}")
    except RateLimitError as exc:
        print(f"Rate limit error: {exc}")
        raise SystemExit(2) from exc
    except ApiError as exc:
        print(f"API error: {exc}")
        raise SystemExit(1) from exc
    finally:
        client.close()


if __name__ == "__main__":
    main()
