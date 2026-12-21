"""Read-only private current-week sleep observations."""

from fastapi import APIRouter, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from backend.guards import AuthenticatedAccount
from backend.schemas import SleepWeekResponse
from backend.sleep_entries import read_sleep_review

router = APIRouter(prefix="/api/sleep-review")


@router.get("", response_model=SleepWeekResponse)
async def get_sleep_review(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    try:
        summary = await run_in_threadpool(read_sleep_review, identity.user_id)
    except ValueError:
        raise HTTPException(503, "The weekly sleep review is unavailable.") from None
    if summary is None:
        raise HTTPException(404, "Save a basic profile before reviewing sleep.")
    return SleepWeekResponse(**vars(summary))
