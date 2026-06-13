
from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.exceptions import IssueNotFoundError
from app.main import app, get_ai_service, get_issue_service
from app.models.issue import (
    Issue,
    IssuePriority,
    IssueStatus,
)


# -------------------------
# Mock Services
# -------------------------

mock_issue_service = Mock()
mock_ai_service = Mock()


def override_issue_service():
    return mock_issue_service


def override_ai_service():
    return mock_ai_service


app.dependency_overrides[get_issue_service] = override_issue_service
app.dependency_overrides[get_ai_service] = override_ai_service

client = TestClient(app)


# -------------------------
# Sample Data
# -------------------------

sample_issue = Issue(
    id=1,
    title="Login Bug",
    description="Users cannot login",
    status=IssueStatus.OPEN,
    priority=IssuePriority.HIGH,
    assignee="Kavya",
)


# -------------------------
# POST /issues
# -------------------------

def test_create_issue():
    mock_issue_service.create_issue.return_value = sample_issue

    response = client.post(
        "/issues/",
        json={
            "title": "Login Bug",
            "description": "Users cannot login",
            "status": "open",
            "priority": "high",
            "assignee": "Kavya",
        },
    )

    assert response.status_code == 201
    assert response.json()["id"] == 1


# -------------------------
# GET /issues
# -------------------------

def test_list_issues():
    mock_issue_service.list_issues.return_value = [sample_issue]

    response = client.get("/issues/")

    assert response.status_code == 200
    assert len(response.json()) == 1


# -------------------------
# GET /issues/{id}
# -------------------------

def test_get_issue():
    mock_issue_service.get_issue.return_value = sample_issue

    response = client.get("/issues/1")

    assert response.status_code == 200
    assert response.json()["id"] == 1


def test_get_issue_not_found():
    mock_issue_service.get_issue.side_effect = (
        IssueNotFoundError("Issue not found")
    )

    response = client.get("/issues/999")

    assert response.status_code == 404

    mock_issue_service.get_issue.side_effect = None


# -------------------------
# PATCH /issues/{id}
# -------------------------

def test_update_issue():
    updated_issue = sample_issue.model_copy(
        update={"status": IssueStatus.CLOSED}
    )

    mock_issue_service.update_issue.return_value = updated_issue

    response = client.patch(
        "/issues/1",
        json={
            "status": "closed"
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "closed"


# -------------------------
# DELETE /issues/{id}
# -------------------------

def test_delete_issue():
    mock_issue_service.delete_issue.return_value = True

    response = client.delete("/issues/1")

    assert response.status_code == 200

    assert response.json() == {
        "message": "Issue deleted successfully"
    }


# -------------------------
# POST /issues/{id}/suggest-priority
# -------------------------

def test_suggest_priority():
    mock_issue_service.get_issue.return_value = sample_issue

    mock_ai_service.suggest_priority.return_value = (
        "critical"
    )

    response = client.post(
        "/issues/1/suggest-priority"
    )

    assert response.status_code == 200

    assert response.json() == {
        "issue_id": 1,
        "suggested_priority": "critical",
    }

