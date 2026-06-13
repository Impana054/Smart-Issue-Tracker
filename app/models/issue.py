"""
Issue data model.

Responsible for:
- Defining the Issue schema using Pydantic
- Validating issue fields (title, description, status, priority, etc.)
- Providing request/response DTOs for API endpoints
"""

from datetime import UTC, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class IssueStatus(str, Enum):
    """Lifecycle status of an issue."""

    OPEN = "open"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"


class IssuePriority(str, Enum):
    """Priority level of an issue."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


def _utc_now() -> datetime:
    return datetime.now(UTC)


class Issue(BaseModel):
    """Represents an issue in the tracker."""

    model_config = ConfigDict(from_attributes=True)

    id: Optional[int] = None
    title: str
    description: str
    status: IssueStatus = IssueStatus.OPEN
    priority: IssuePriority = IssuePriority.MEDIUM
    assignee: Optional[str] = None
    created_at: datetime = Field(default_factory=_utc_now)
    updated_at: datetime = Field(default_factory=_utc_now)


class IssueCreate(BaseModel):
    """Schema for creating a new issue."""

    title: str
    description: str
    status: IssueStatus = IssueStatus.OPEN
    priority: IssuePriority = IssuePriority.MEDIUM
    assignee: Optional[str] = None


class IssueUpdate(BaseModel):
    """Schema for updating an existing issue (partial updates)."""

    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[IssueStatus] = None
    priority: Optional[IssuePriority] = None
    assignee: Optional[str] = None
