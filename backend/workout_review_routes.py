"""Read-only private current-week workout observations."""

from fastapi import APIRouter, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from backend.guards import AuthenticatedAccount
from backend.schemas import WorkoutWeekResponse
from backend.workout_reviews import WorkoutReviewLimitExceeded, read_workout_review

router = APIRouter(prefix="/api/workout-review")


@router.get("", response_model=WorkoutWeekResponse)
async def get_workout_review(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    try:
        summary = await run_in_threadpool(read_workout_review, identity.user_id)
    except WorkoutReviewLimitExceeded:
        raise HTTPException(409, "The weekly workout review exceeds its supported limit.") from None
    except ValueError:
        raise HTTPException(503, "The weekly workout review is unavailable.") from None
    if summary is None:
        raise HTTPException(404, "Save a basic profile before reviewing workouts.")
    return WorkoutWeekResponse(
        week_start=summary.week_start, week_end=summary.week_end,
        workout_dates=summary.workout_dates, exercise_records=summary.exercise_records,
        completed_sets=summary.completed_sets, exercises=[vars(item) for item in summary.exercises],
        experience_dates=summary.experience_dates, difficulty_counts=dict(summary.difficulty_counts),
        fatigue_counts=dict(summary.fatigue_counts), omitted_difficulty=summary.omitted_difficulty,
        omitted_fatigue=summary.omitted_fatigue,
    )
