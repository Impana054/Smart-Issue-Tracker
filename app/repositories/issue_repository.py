"""
Issue repository — SQLite data access layer.

Responsible for:
- All database operations related to issues (CRUD)
- SQLite connection management and query execution
- Mapping database rows to Issue model instances

This is the only module that should interact directly with the database.
"""

import sqlite3
from datetime import UTC, datetime
from typing import Optional

from app.models.issue import Issue, IssueCreate, IssuePriority, IssueStatus, IssueUpdate

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL,
    priority TEXT NOT NULL,
    assignee TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)
"""

_ALLOWED_UPDATE_COLUMNS = frozenset({"title", "description", "status", "priority", "assignee"})


class IssueRepository:
    """Handles persistence of Issue entities in SQLite."""

    def __init__(self, db_path: str) -> None:
        """Initialize the repository and ensure the issues table exists."""
        self._db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(_CREATE_TABLE_SQL)

    def _row_to_issue(self, row: sqlite3.Row) -> Issue:
        return Issue(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            status=IssueStatus(row["status"]),
            priority=IssuePriority(row["priority"]),
            assignee=row["assignee"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    def create(self, issue: IssueCreate) -> Issue:
        """Insert a new issue into the database."""
        now = datetime.now(UTC)
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO issues (
                    title, description, status, priority, assignee, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    issue.title,
                    issue.description,
                    issue.status.value,
                    issue.priority.value,
                    issue.assignee,
                    now.isoformat(),
                    now.isoformat(),
                ),
            )
            issue_id = cursor.lastrowid

        return Issue(
            id=issue_id,
            title=issue.title,
            description=issue.description,
            status=issue.status,
            priority=issue.priority,
            assignee=issue.assignee,
            created_at=now,
            updated_at=now,
        )

    def get_by_id(self, issue_id: int) -> Optional[Issue]:
        """Retrieve an issue by its ID."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM issues WHERE id = ?",
                (issue_id,),
            ).fetchone()

        if row is None:
            return None

        return self._row_to_issue(row)

    def get_all(self, status_filter: Optional[str] = None) -> list[Issue]:
        """Retrieve all issues, optionally filtered by status."""
        with self._connect() as conn:
            if status_filter is not None:
                rows = conn.execute(
                    "SELECT * FROM issues WHERE status = ? ORDER BY id",
                    (status_filter,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM issues ORDER BY id",
                ).fetchall()

        return [self._row_to_issue(row) for row in rows]

    def update(self, issue_id: int, data: IssueUpdate) -> Optional[Issue]:
        """Update an existing issue with the provided fields."""
        updates = data.model_dump(exclude_none=True)
        if not updates:
            return self.get_by_id(issue_id)

        set_clauses: list[str] = []
        values: list[object] = []

        for column, value in updates.items():
            if column not in _ALLOWED_UPDATE_COLUMNS:
                continue
            if isinstance(value, (IssueStatus, IssuePriority)):
                value = value.value
            set_clauses.append(f"{column} = ?")
            values.append(value)

        if not set_clauses:
            return self.get_by_id(issue_id)

        now = datetime.now(UTC)
        set_clauses.append("updated_at = ?")
        values.append(now.isoformat())
        values.append(issue_id)

        with self._connect() as conn:
            cursor = conn.execute(
                f"UPDATE issues SET {', '.join(set_clauses)} WHERE id = ?",
                values,
            )
            if cursor.rowcount == 0:
                return None

        return self.get_by_id(issue_id)

    def delete(self, issue_id: int) -> bool:
        """Delete an issue by its ID. Returns True if deleted."""
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM issues WHERE id = ?",
                (issue_id,),
            )
            return cursor.rowcount > 0
