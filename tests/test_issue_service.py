import pytest
from unittest.mock import Mock

from app.exceptions import IssueNotFoundError, ValidationError
from app.models.issue import (
    Issue,
    IssueCreate,
    IssuePriority,
    IssueStatus,
    IssueUpdate,
)
from app.services.issue_service import IssueService


@pytest.fixture
def mock_repository():
    return Mock()


@pytest.fixture
def issue_service(mock_repository):
    return IssueService(mock_repository)


@pytest.fixture
def sample_issue():
    return Issue(
        id=1,
        title="Login Bug",
        description="Users cannot login",
        status=IssueStatus.OPEN,
        priority=IssuePriority.HIGH,
        assignee="Kavya",
    )


def test_create_issue_with_valid_data(issue_service, mock_repository, sample_issue):
    """Should create issue successfully."""

    issue_data = IssueCreate(
        title="Login Bug",
        description="Users cannot login",
        status=IssueStatus.OPEN,
        priority=IssuePriority.HIGH,
        assignee="Kavya",
    )

    mock_repository.create.return_value = sample_issue

    result = issue_service.create_issue(issue_data)

    assert result == sample_issue
    mock_repository.create.assert_called_once_with(issue_data)


def test_create_issue_with_empty_title_raises_validation_error(issue_service):
    """Should reject empty title."""

    issue_data = IssueCreate(
        title="   ",
        description="Valid description",
    )

    with pytest.raises(ValidationError):
        issue_service.create_issue(issue_data)


def test_get_existing_issue(issue_service, mock_repository, sample_issue):
    """Should return issue when it exists."""

    mock_repository.get_by_id.return_value = sample_issue

    result = issue_service.get_issue(1)

    assert result == sample_issue
    mock_repository.get_by_id.assert_called_once_with(1)


def test_get_invalid_issue_raises_not_found(issue_service, mock_repository):
    """Should raise IssueNotFoundError."""

    mock_repository.get_by_id.return_value = None

    with pytest.raises(IssueNotFoundError):
        issue_service.get_issue(999)

    mock_repository.get_by_id.assert_called_once_with(999)


def test_update_issue_success(issue_service, mock_repository, sample_issue):
    """Should update issue successfully."""

    update_data = IssueUpdate(
        status=IssueStatus.CLOSED
    )

    updated_issue = sample_issue.model_copy(
        update={"status": IssueStatus.CLOSED}
    )

    mock_repository.update.return_value = updated_issue

    result = issue_service.update_issue(1, update_data)

    assert result.status == IssueStatus.CLOSED

    mock_repository.update.assert_called_once_with(
        1,
        update_data,
    )


def test_update_nonexistent_issue_raises_not_found(
    issue_service,
    mock_repository,
):
    """Should raise IssueNotFoundError."""

    update_data = IssueUpdate(
        status=IssueStatus.CLOSED
    )

    mock_repository.update.return_value = None

    with pytest.raises(IssueNotFoundError):
        issue_service.update_issue(999, update_data)


def test_delete_issue_success(issue_service, mock_repository):
    """Should delete issue."""

    mock_repository.delete.return_value = True

    result = issue_service.delete_issue(1)

    assert result is True

    mock_repository.delete.assert_called_once_with(1)


def test_delete_issue_not_found(issue_service, mock_repository):
    """Should raise IssueNotFoundError."""

    mock_repository.delete.return_value = False

    with pytest.raises(IssueNotFoundError):
        issue_service.delete_issue(999)


def test_create_issue_with_empty_description_raises_validation_error(
    issue_service,
):
    """Should reject empty description."""

    issue_data = IssueCreate(
        title="Valid Title",
        description="   ",
    )

    with pytest.raises(ValidationError):
        issue_service.create_issue(issue_data)


def test_create_issue_with_blank_assignee_raises_validation_error(
    issue_service,
):
    """Should reject blank assignee."""

    issue_data = IssueCreate(
        title="Valid Title",
        description="Valid Description",
        assignee="   ",
    )

    with pytest.raises(ValidationError):
        issue_service.create_issue(issue_data)