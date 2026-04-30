from __future__ import annotations

import time
from datetime import datetime

import httpx

from clients.base import IssueApiClient
from clients.exceptions import ApiError, RateLimitError, TemporaryApiError
from domain.models import Issue


class GitHubIssueApiClient(IssueApiClient):
    BASE_URL = "https://api.github.com"

    def __init__(
        self,
        token: str | None = None,
        *,
        max_retries: int = 3,
        backoff_seconds: float = 0.5,
        client: httpx.Client | None = None,
    ) -> None:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "python-advanced-learning-project",
        }
        if token:
            headers["Authorization"] = f"Bearer {token}"

        self.max_retries = max_retries
        self.backoff_seconds = backoff_seconds
        self._owns_client = client is None
        self.client = client or httpx.Client(
            base_url=self.BASE_URL,
            headers=headers,
            timeout=15.0,
            follow_redirects=True,
        )

    def _request_with_retry(
        self, url: str, params: dict | None = None
    ) -> httpx.Response:
        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                response = self.client.get(url, params=params)
                if response.status_code in {500, 502, 503, 504}:
                    raise TemporaryApiError(
                        f"Transient GitHub error {response.status_code}: {response.text}"
                    )
                if response.status_code in {403, 429}:
                    raise RateLimitError(
                        "GitHub rate limit reached. Add GITHUB_TOKEN or wait before retrying."
                    )
                response.raise_for_status()
                return response
            except RateLimitError:
                raise
            except (
                TemporaryApiError,
                httpx.TimeoutException,
                httpx.NetworkError,
            ) as exc:
                last_error = exc
                if attempt >= self.max_retries:
                    break
                time.sleep(self.backoff_seconds * (2**attempt))
            except httpx.HTTPStatusError as exc:
                raise ApiError(f"GitHub request failed: {exc}") from exc

        raise ApiError(
            f"GitHub request failed after retries: {last_error}"
        ) from last_error

    def fetch_issues(self, owner: str, repo: str, limit: int = 50) -> list[Issue]:
        per_page = min(100, max(1, limit))
        url = f"/repos/{owner}/{repo}/issues"
        issues: list[Issue] = []
        params: dict[str, object] | None = {
            "state": "all",
            "per_page": per_page,
            "page": 1,
        }

        while url and len(issues) < limit:
            response = self._request_with_retry(url=url, params=params)
            payload = response.json()

            for item in payload:
                issues.append(
                    Issue(
                        id=item["id"],
                        title=item["title"],
                        state=item["state"],
                        author=item["user"]["login"],
                        comments=item["comments"],
                        created_at=datetime.fromisoformat(
                            item["created_at"].replace("Z", "+00:00")
                        ),
                        is_pull_request="pull_request" in item,
                    )
                )
                if len(issues) >= limit:
                    break

            next_link = response.links.get("next")
            url = next_link["url"] if next_link else ""
            params = None  # Pagination URL already contains query params.

        return issues[:limit]

    def close(self) -> None:
        if self._owns_client:
            self.client.close()
