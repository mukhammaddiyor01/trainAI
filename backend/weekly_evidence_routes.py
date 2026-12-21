"""Read-only weekly observation coverage for the signed-in owner."""

from dataclasses import asdict

from fastapi import APIRouter, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from backend.guards import AuthenticatedAccount
from backend.schemas import WeeklyEvidenceResponse
from backend.weekly_evidence import read_weekly_evidence

router = APIRouter(prefix="/api/weekly-evidence")


@router.get("", response_model=WeeklyEvidenceResponse)
async def get_weekly_evidence(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    try:
        summary = await run_in_threadpool(read_weekly_evidence, identity.user_id)
    except ValueError:
        raise HTTPException(503, "The weekly summary is unavailable.") from None
    if summary is None:
        raise HTTPException(404, "Save a basic profile before reviewing the week.")
    return WeeklyEvidenceResponse(**asdict(summary))
