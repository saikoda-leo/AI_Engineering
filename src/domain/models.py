from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(slots=True)
class Issue:
    id: int
    title: str
    state: str
    author: str
    comments: int
    created_at: datetime
    is_pull_request: bool = False


@dataclass(slots=True)
class ContributorScore:
    username: str
    score: float
    reason: str = ""


@dataclass(slots=True)
class AnalysisReport:
    owner: str
    repo: str
    total_items: int
    open_items: int
    closed_items: int
    top_contributors: list[ContributorScore] = field(default_factory=list)
