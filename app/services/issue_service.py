"""
Issue service — business logic layer.

Responsible for:
- Orchestrating issue CRUD operations via the repository
- Enforcing business rules and validation beyond schema checks
- Coordinating with AIService for priority suggestions

Dependencies are injected via the constructor (Dependency Inversion).
"""

from typing import Optional

from app.exceptions import IssueNotFoundError, ValidationError
from app.models.issue import Issue, IssueCreate, IssueUpdate
from app.repositories.issue_repository import IssueRepository


class IssueService:
    """Provides business logic for managing issues."""

    def __init__(self, repository: IssueRepository) -> None:
        """
        Initialize the service with an injected repository.

        Args:
            repository: Data-access layer for persisting issues.
        """
        self._repository = repository

    def _validate_title(self, title: str) -> None:
        """Ensure the title is non-empty after stripping whitespace."""
        if not title.strip():
            raise ValidationError("Title cannot be empty")

    def _validate_description(self, description: str) -> None:
        """Ensure the description is non-empty after stripping whitespace."""
        if not description.strip():
            raise ValidationError("Description cannot be empty")

    def _validate_assignee(self, assignee: Optional[str]) -> None:
        """Ensure assignee is not blank when a value is provided."""
        if assignee is not None and not assignee.strip():
            raise ValidationError("Assignee cannot be blank")

    def _validate_create(self, data: IssueCreate) -> None:
        """Run all validation rules for issue creation."""
        self._validate_title(data.title)
        self._validate_description(data.description)
        self._validate_assignee(data.assignee)

    def _validate_update(self, data: IssueUpdate) -> None:
        """Run validation rules only for fields present in the update payload."""
        updates = data.model_dump(exclude_unset=True)

        if "title" in updates:
            self._validate_title(updates["title"])
        if "description" in updates:
            self._validate_description(updates["description"])
        if "assignee" in updates:
            self._validate_assignee(updates["assignee"])

    def create_issue(self, data: IssueCreate) -> Issue:
        """
        Create a new issue after validating the input.

        Args:
            data: Fields for the new issue.

        Returns:
            The persisted issue with generated id and timestamps.

        Raises:
            ValidationError: If title, description, or assignee is invalid.
        """
        self._validate_create(data)
        return self._repository.create(data)

    def get_issue(self, issue_id: int) -> Issue:
        """
        Retrieve an issue by its id.

        Args:
            issue_id: Primary key of the issue.

        Returns:
            The matching issue.

        Raises:
            IssueNotFoundError: If no issue exists with the given id.
        """
        issue = self._repository.get_by_id(issue_id)
        if issue is None:
            raise IssueNotFoundError(f"Issue {issue_id} not found")
        return issue

    def list_issues(self, status_filter: Optional[str] = None) -> list[Issue]:
        """
        List all issues, optionally filtered by status.

        Args:
            status_filter: When provided, return only issues with this status.

        Returns:
            A list of issues ordered by id.
        """
        return self._repository.get_all(status_filter)

    def update_issue(self, issue_id: int, data: IssueUpdate) -> Issue:
        """
        Update an existing issue after validating changed fields.

        Args:
            issue_id: Primary key of the issue to update.
            data: Partial fields to apply.

        Returns:
            The updated issue.

        Raises:
            ValidationError: If any provided field fails validation.
            IssueNotFoundError: If no issue exists with the given id.
        """
        self._validate_update(data)
        issue = self._repository.update(issue_id, data)
        if issue is None:
            raise IssueNotFoundError(f"Issue {issue_id} not found")
        return issue

    def delete_issue(self, issue_id: int) -> bool:
        """
        Delete an issue by its id.

        Args:
            issue_id: Primary key of the issue to delete.

        Returns:
            True when the issue was deleted.

        Raises:
            IssueNotFoundError: If no issue exists with the given id.
        """
        deleted = self._repository.delete(issue_id)
        if not deleted:
            raise IssueNotFoundError(f"Issue {issue_id} not found")
        return True
