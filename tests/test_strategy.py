from datetime import datetime

from domain.models import Issue
from patterns.strategy import BalancedScoringStrategy


def test_balanced_strategy_ranks_highest_score_first() -> None:
    issues = [
        Issue(
            id=1,
            title="Issue A",
            state="closed",
            author="alice",
            comments=5,
            created_at=datetime.now(),
        ),
        Issue(
            id=2,
            title="Issue B",
            state="open",
            author="bob",
            comments=1,
            created_at=datetime.now(),
        ),
        Issue(
            id=3,
            title="Issue C",
            state="closed",
            author="alice",
            comments=0,
            created_at=datetime.now(),
        ),
    ]

    ranking = BalancedScoringStrategy().calculate_scores(issues)
    assert ranking[0].username == "alice"
    assert ranking[0].score > ranking[1].score
