"""Guarded API for private, user-reported workout logs."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from backend.guards import AuthenticatedAccount, require_same_origin
from backend.request_validation import read_json
from backend.schemas import (
    WorkoutLogInput,
    WorkoutLogListResponse,
    WorkoutLogResponse,
    WorkoutLogSetResponse,
)
from backend.services.workout_logs import LoggedWorkoutSet, WorkoutLogDetails
from backend.workout_log_entries import list_recent_workout_logs, save_workout_log


router = APIRouter(prefix="/api/workout-logs")
MAX_WORKOUT_LOG_BYTES = 2048


def _response(details: WorkoutLogDetails) -> WorkoutLogResponse:
    return WorkoutLogResponse(
        local_date=details.local_date,
        exercise_id=details.exercise_id,
        sets=[WorkoutLogSetResponse(
            repetitions=entry.repetitions,
            hold_seconds=entry.hold_seconds,
        ) for entry in details.sets],
    )


@router.get("", response_model=WorkoutLogListResponse)
async def get_workout_logs(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    entries = await run_in_threadpool(list_recent_workout_logs, identity.user_id)
    return WorkoutLogListResponse(items=[_response(entry) for entry in entries])


@router.put("", response_model=WorkoutLogResponse,
            dependencies=[Depends(require_same_origin)])
async def put_workout_log(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    values = await read_json(request, MAX_WORKOUT_LOG_BYTES)
    try:
        incoming = WorkoutLogInput.model_validate(values)
    except ValidationError:
        raise HTTPException(422, "Enter a valid date, reviewed exercise, and completed sets.") from None
    details = WorkoutLogDetails(
        local_date=date.fromisoformat(incoming.local_date),
        exercise_id=incoming.exercise_id,
        sets=tuple(LoggedWorkoutSet(item.repetitions, item.hold_seconds) for item in incoming.sets),
    )
    saved = await run_in_threadpool(save_workout_log, identity.user_id, details)
    return _response(saved)
