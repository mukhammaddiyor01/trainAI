"""Read-only private current-week meal observations."""
from fastapi import APIRouter, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from backend.guards import AuthenticatedAccount
from backend.meal_logs import MealReviewLimitExceeded, read_meal_week
from backend.schemas import MealWeekResponse

router = APIRouter(prefix="/api/meal-review")


@router.get("", response_model=MealWeekResponse)
async def get_meal_review(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    try:
        summary = await run_in_threadpool(read_meal_week, identity.user_id)
    except MealReviewLimitExceeded:
        raise HTTPException(409, "The weekly meal review exceeds its supported limit.") from None
    if summary is None:
        raise HTTPException(404, "Save a basic profile before reviewing meals.")
    return MealWeekResponse(**vars(summary))
