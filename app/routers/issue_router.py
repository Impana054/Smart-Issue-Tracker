from fastapi import APIRouter, Depends, status

from app.models.issue import Issue, IssueCreate, IssueUpdate
from app.services.issue_service import IssueService
from app.services.ai_service import AIPriorityService
from app.main import get_issue_service, get_ai_service

router = APIRouter(
    prefix="/issues",
    tags=["issues"]
)


@router.post("/", response_model=Issue, status_code=status.HTTP_201_CREATED)
def create_issue(
    issue: IssueCreate,
    service: IssueService = Depends(get_issue_service)
):
    return service.create_issue(issue)


@router.get("/", response_model=list[Issue])
def list_issues(
    status_filter: str | None = None,
    service: IssueService = Depends(get_issue_service)
):
    return service.list_issues(status_filter)


@router.get("/{issue_id}", response_model=Issue)
def get_issue(
    issue_id: int,
    service: IssueService = Depends(get_issue_service)
):
    return service.get_issue(issue_id)


@router.patch("/{issue_id}", response_model=Issue)
def update_issue(
    issue_id: int,
    data: IssueUpdate,
    service: IssueService = Depends(get_issue_service)
):
    return service.update_issue(issue_id, data)


@router.delete("/{issue_id}")
def delete_issue(
    issue_id: int,
    service: IssueService = Depends(get_issue_service)
):
    service.delete_issue(issue_id)

    return {
        "message": "Issue deleted successfully"
    }


@router.post("/{issue_id}/suggest-priority")
def suggest_priority(
    issue_id: int,
    service: IssueService = Depends(get_issue_service),
    ai_service: AIPriorityService = Depends(get_ai_service)
):
    issue = service.get_issue(issue_id)

    priority = ai_service.suggest_priority(
        issue.title,
        issue.description
    )

    return {
        "issue_id": issue.id,
        "suggested_priority": priority
    }