from __future__ import annotations

from abc import ABC, abstractmethod

from domain.models import Issue


class IssueRepository(ABC):
    @abstractmethod
    def save_many(self, owner: str, repo: str, issues: list[Issue]) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_many(self, owner: str, repo: str) -> list[Issue]:
        raise NotImplementedError
