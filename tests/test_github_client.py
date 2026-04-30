from __future__ import annotations

from datetime import datetime, timezone

import httpx
import pytest

from clients.exceptions import RateLimitError
from clients.github_client import GitHubIssueApiClient


def _issue_payload(issue_id: int, author: str = "alice") -> dict:
    return {
        "id": issue_id,
        "title": f"Issue {issue_id}",
        "state": "open",
        "user": {"login": author},
        "comments": 0,
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }


def test_fetch_issues_paginates_until_limit() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        page = request.url.params.get("page")
        if page == "1":
            return httpx.Response(
                200,
                json=[_issue_payload(1), _issue_payload(2)],
                headers={
                    "Link": '<https://api.github.com/repos/o/r/issues?state=all&per_page=2&page=2>; rel="next"'
                },
            )
        return httpx.Response(200, json=[_issue_payload(3), _issue_payload(4)])

    client = httpx.Client(
        transport=httpx.MockTransport(handler), base_url="https://api.github.com"
    )
    api = GitHubIssueApiClient(client=client)

    issues = api.fetch_issues(owner="o", repo="r", limit=3)
    assert len(issues) == 3
    assert [i.id for i in issues] == [1, 2, 3]


def test_fetch_issues_retries_transient_failures() -> None:
    attempts = {"count": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        attempts["count"] += 1
        if attempts["count"] < 3:
            return httpx.Response(503, text="service unavailable")
        return httpx.Response(200, json=[_issue_payload(10)])

    client = httpx.Client(
        transport=httpx.MockTransport(handler), base_url="https://api.github.com"
    )
    api = GitHubIssueApiClient(client=client, max_retries=3, backoff_seconds=0)

    issues = api.fetch_issues(owner="o", repo="r", limit=1)
    assert len(issues) == 1
    assert attempts["count"] == 3


def test_fetch_issues_raises_rate_limit_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, text="rate limited")

    client = httpx.Client(
        transport=httpx.MockTransport(handler), base_url="https://api.github.com"
    )
    api = GitHubIssueApiClient(client=client)

    with pytest.raises(RateLimitError):
        api.fetch_issues(owner="o", repo="r", limit=1)
