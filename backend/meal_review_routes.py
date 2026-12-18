"""Read-only private current-week meal observations."""
from fastapi import APIRouter, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from backend.guards import AuthenticatedAccount
from backend.meal_logs import MealReviewLimitExceeded, read_meal_review
from backend.schemas import MealWeekResponse

router = APIRouter(prefix="/api/meal-review")


@router.get("", response_model=MealWeekResponse)
async def get_meal_review(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    try:
        review = await run_in_threadpool(read_meal_review, identity.user_id)
    except MealReviewLimitExceeded:
        raise HTTPException(409, "The weekly meal review exceeds its supported limit.") from None
    if review is None:
        raise HTTPException(404, "Save a basic profile before reviewing meals.")
    summary, comparison = review
    return MealWeekResponse(**vars(summary), energy_comparison=None if comparison is None else vars(comparison))
