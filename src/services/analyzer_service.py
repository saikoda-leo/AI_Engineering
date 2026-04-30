from __future__ import annotations

from clients.base import IssueApiClient
from domain.models import AnalysisReport
from patterns.observer import Subject
from patterns.strategy import ScoringStrategy
from repository.base import IssueRepository


class RepoAnalyzerService(Subject):
    def __init__(
        self,
        api_client: IssueApiClient,
        repository: IssueRepository,
        strategy: ScoringStrategy,
    ) -> None:
        super().__init__()
        self.api_client = api_client
        self.repository = repository
        self.strategy = strategy

    def analyze(self, owner: str, repo: str, limit: int = 50) -> AnalysisReport:
        self.notify("analysis_started", {"owner": owner, "repo": repo, "limit": limit})

        issues = self.api_client.fetch_issues(owner=owner, repo=repo, limit=limit)
        self.repository.save_many(owner=owner, repo=repo, issues=issues)

        open_items = sum(1 for i in issues if i.state == "open")
        closed_items = sum(1 for i in issues if i.state == "closed")
        top_contributors = self.strategy.calculate_scores(issues)

        report = AnalysisReport(
            owner=owner,
            repo=repo,
            total_items=len(issues),
            open_items=open_items,
            closed_items=closed_items,
            top_contributors=top_contributors[:5],
        )
        self.notify(
            "analysis_completed",
            {"owner": owner, "repo": repo, "total_items": report.total_items},
        )
        return report
