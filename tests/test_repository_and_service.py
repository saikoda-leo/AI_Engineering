from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from clients.base import IssueApiClient
from domain.models import ContributorScore, Issue
from patterns.observer import Observer
from patterns.strategy import ScoringStrategy
from repository.base import IssueRepository
from repository.sqlite_repository import SQLiteIssueRepository
from services.analyzer_service import RepoAnalyzerService


def _issue(
    issue_id: int, created_at: datetime, state: str = "open", author: str = "alice"
) -> Issue:
    return Issue(
        id=issue_id,
        title=f"Issue {issue_id}",
        state=state,
        author=author,
        comments=1,
        created_at=created_at,
    )


class FakeClient(IssueApiClient):
    def __init__(self, issues: list[Issue]) -> None:
        self.issues = issues

    def fetch_issues(self, owner: str, repo: str, limit: int = 50) -> list[Issue]:
        return self.issues[:limit]


class FakeRepo(IssueRepository):
    def __init__(self) -> None:
        self.saved: list[Issue] = []

    def save_many(self, owner: str, repo: str, issues: list[Issue]) -> None:
        self.saved = issues

    def get_many(self, owner: str, repo: str) -> list[Issue]:
        return self.saved


class FakeStrategy(ScoringStrategy):
    def calculate_scores(self, issues: list[Issue]) -> list[ContributorScore]:
        return [
            ContributorScore(username="alice", score=float(len(issues)), reason="fake")
        ]


def test_sqlite_repository_save_and_get_many(tmp_path: Path) -> None:
    db_path = tmp_path / "issues.db"
    repo = SQLiteIssueRepository(db_path)
    now = datetime.now(timezone.utc)
    issues = [
        _issue(1, now - timedelta(minutes=1), state="closed", author="bob"),
        _issue(2, now, state="open", author="alice"),
    ]

    repo.save_many("o", "r", issues)
    loaded = repo.get_many("o", "r")

    assert len(loaded) == 2
    assert loaded[0].id == 2  # newest first due to ORDER BY created_at DESC
    assert loaded[1].id == 1


def test_repo_analyzer_service_generates_report_and_notifies() -> None:
    issues = [
        _issue(1, datetime.now(timezone.utc), state="open"),
        _issue(2, datetime.now(timezone.utc), state="closed"),
    ]
    service = RepoAnalyzerService(FakeClient(issues), FakeRepo(), FakeStrategy())

    events: list[str] = []

    class EventObserver(Observer):
        def update(self, event_name: str, payload: dict) -> None:
            events.append(event_name)

    service.attach(EventObserver())
    report = service.analyze("o", "r", limit=2)

    assert report.total_items == 2
    assert report.open_items == 1
    assert report.closed_items == 1
    assert report.top_contributors[0].username == "alice"
    assert events == ["analysis_started", "analysis_completed"]
