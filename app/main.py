from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import IssueNotFoundError, ValidationError
from app.repositories.issue_repository import IssueRepository
from app.services.issue_service import IssueService
from app.services.ai_service import AIPriorityService

app = FastAPI(
    title="Smart Issue Tracker",
    version="1.0.0"
)

# Dependencies
repository = IssueRepository("issues.db")
issue_service = IssueService(repository)
ai_service = AIPriorityService()


def get_issue_service() -> IssueService:
    return issue_service


def get_ai_service() -> AIPriorityService:
    return ai_service


# Exception Handlers
@app.exception_handler(IssueNotFoundError)
async def issue_not_found_handler(
    request: Request,
    exc: IssueNotFoundError
):
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)}
    )


@app.exception_handler(ValidationError)
async def validation_error_handler(
    request: Request,
    exc: ValidationError
):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)}
    )


from app.routers.issue_router import router

app.include_router(router)