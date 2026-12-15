"""Guarded API for private workout-day experience reports."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from backend.guards import AuthenticatedAccount, require_same_origin
from backend.request_validation import read_json
from backend.schemas import WorkoutExperienceInput, WorkoutExperienceListResponse, WorkoutExperienceResponse
from backend.services.workout_experiences import WorkoutExperienceDetails
from backend.workout_experiences import list_recent_workout_experiences, save_workout_experience


router = APIRouter(prefix="/api/workout-experiences")
MAX_WORKOUT_EXPERIENCE_BYTES = 2048


def _response(report: WorkoutExperienceDetails) -> WorkoutExperienceResponse:
    return WorkoutExperienceResponse(local_date=report.local_date,
                                     difficulty=report.difficulty, fatigue=report.fatigue)


@router.get("", response_model=WorkoutExperienceListResponse)
async def get_workout_experiences(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    reports = await run_in_threadpool(list_recent_workout_experiences, identity.user_id)
    return WorkoutExperienceListResponse(items=[_response(report) for report in reports])


@router.put("", response_model=WorkoutExperienceResponse,
            dependencies=[Depends(require_same_origin)])
async def put_workout_experience(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    values = await read_json(request, MAX_WORKOUT_EXPERIENCE_BYTES)
    try:
        incoming = WorkoutExperienceInput.model_validate(values)
    except ValidationError:
        raise HTTPException(422, "Enter a valid date and supported experience answers.") from None
    report = WorkoutExperienceDetails(date.fromisoformat(incoming.local_date), incoming.difficulty, incoming.fatigue)
    saved = await run_in_threadpool(save_workout_experience, identity.user_id, report)
    return _response(saved)
