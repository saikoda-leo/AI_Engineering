from __future__ import annotations

from abc import ABC, abstractmethod
from collections import defaultdict

from domain.models import ContributorScore, Issue


class ScoringStrategy(ABC):
    @abstractmethod
    def calculate_scores(self, issues: list[Issue]) -> list[ContributorScore]:
        raise NotImplementedError


class BalancedScoringStrategy(ScoringStrategy):
    """Score = closed issues*2 + open issues*0.5 + comments*0.2."""

    def calculate_scores(self, issues: list[Issue]) -> list[ContributorScore]:
        score_map: dict[str, float] = defaultdict(float)

        for issue in issues:
            if issue.state == "closed":
                score_map[issue.author] += 2
            else:
                score_map[issue.author] += 0.5

            score_map[issue.author] += issue.comments * 0.2

        ranking = [
            ContributorScore(
                username=username, score=round(score, 2), reason="balanced"
            )
            for username, score in score_map.items()
        ]
        ranking.sort(key=lambda x: x.score, reverse=True)
        return ranking


class VelocityScoringStrategy(ScoringStrategy):
    """Favor throughput: score = closed issues*3 + open issues*0.2."""

    def calculate_scores(self, issues: list[Issue]) -> list[ContributorScore]:
        score_map: dict[str, float] = defaultdict(float)
        for issue in issues:
            score_map[issue.author] += 3 if issue.state == "closed" else 0.2

        ranking = [
            ContributorScore(
                username=username, score=round(score, 2), reason="velocity"
            )
            for username, score in score_map.items()
        ]
        ranking.sort(key=lambda x: x.score, reverse=True)
        return ranking
