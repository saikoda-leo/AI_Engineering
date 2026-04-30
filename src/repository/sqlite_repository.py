from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

from domain.models import Issue
from repository.base import IssueRepository


class SQLiteIssueRepository(IssueRepository):
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS issues (
                    owner TEXT NOT NULL,
                    repo TEXT NOT NULL,
                    issue_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    state TEXT NOT NULL,
                    author TEXT NOT NULL,
                    comments INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    is_pull_request INTEGER NOT NULL,
                    PRIMARY KEY (owner, repo, issue_id)
                )
                """)

    def save_many(self, owner: str, repo: str, issues: list[Issue]) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.executemany(
                """
                INSERT OR REPLACE INTO issues
                (owner, repo, issue_id, title, state, author, comments, created_at, is_pull_request)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        owner,
                        repo,
                        issue.id,
                        issue.title,
                        issue.state,
                        issue.author,
                        issue.comments,
                        issue.created_at.isoformat(),
                        int(issue.is_pull_request),
                    )
                    for issue in issues
                ],
            )

    def get_many(self, owner: str, repo: str) -> list[Issue]:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT issue_id, title, state, author, comments, created_at, is_pull_request
                FROM issues
                WHERE owner = ? AND repo = ?
                ORDER BY created_at DESC
                """,
                (owner, repo),
            ).fetchall()

        return [
            Issue(
                id=row[0],
                title=row[1],
                state=row[2],
                author=row[3],
                comments=row[4],
                created_at=datetime.fromisoformat(row[5]),
                is_pull_request=bool(row[6]),
            )
            for row in rows
        ]
