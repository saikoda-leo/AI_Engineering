from __future__ import annotations

from abc import ABC, abstractmethod

from domain.models import Issue


class IssueApiClient(ABC):
    @abstractmethod
    def fetch_issues(self, owner: str, repo: str, limit: int = 50) -> list[Issue]:
        raise NotImplementedError
