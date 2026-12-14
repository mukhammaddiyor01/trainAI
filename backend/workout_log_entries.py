"""Owner-scoped storage for manually reported exercise sets."""

from datetime import date, datetime, timedelta, timezone
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import delete, select, tuple_

from backend.catalogs import load_exercises
from backend.database import session_scope
from backend.models import Profile, WorkoutLogSet
from backend.services.catalogs import ExerciseDetails
from backend.services.profiles import validate_profile
from backend.services.workout_logs import (
    InvalidWorkoutLog,
    LoggedWorkoutSet,
    WorkoutLogDetails,
    WorkoutSetInput,
    validate_workout_log,
)


MAX_RECENT_WORKOUT_LOGS = 20


class WorkoutLogProfileRequired(ValueError):
    """A saved profile is needed to date a workout in the owner's time zone."""


def _validated_for_owner(
    details: WorkoutLogDetails, exercise: ExerciseDetails, today: date,
) -> WorkoutLogDetails:
    if type(details) is not WorkoutLogDetails or type(details.sets) is not tuple:
        raise InvalidWorkoutLog("A validated workout log is required.")
    if not 1 <= len(details.sets) <= 20:
        raise InvalidWorkoutLog("Record from 1 to 20 completed sets.")
    inputs = []
    for entry in details.sets:
        if type(entry) is not LoggedWorkoutSet:
            raise InvalidWorkoutLog("Each set must contain supported workout data.")
        inputs.append(WorkoutSetInput(entry.repetitions, entry.hold_seconds))
    return validate_workout_log(details.local_date, exercise, inputs, today)


def save_workout_log(
    user_id: UUID,
    details: WorkoutLogDetails,
    now_utc: datetime | None = None,
) -> WorkoutLogDetails:
    """Save or explicitly correct one owner's date/exercise record atomically."""
    if now_utc is None:
        now_utc = datetime.now(timezone.utc)
    if type(now_utc) is not datetime or now_utc.utcoffset() != timedelta(0):
        raise ValueError("An aware UTC clock value is required.")
    if type(details) is not WorkoutLogDetails:
        raise InvalidWorkoutLog("A validated workout log is required.")
    exercises = {exercise.id: exercise for exercise in load_exercises()}
    exercise = exercises.get(details.exercise_id)
    if exercise is None:
        raise InvalidWorkoutLog("Choose an exercise from the reviewed catalog.")

    with session_scope() as session:
        profile_row = session.scalar(select(Profile).where(Profile.user_id == user_id).with_for_update())
        if profile_row is None:
            raise WorkoutLogProfileRequired("Save a basic profile before recording a workout.")
        profile = validate_profile(profile_row.age, profile_row.height_cm,
                                   profile_row.weight_kg, profile_row.timezone)
        today = now_utc.astimezone(ZoneInfo(profile.timezone)).date()
        entry = _validated_for_owner(details, exercise, today)
        session.execute(delete(WorkoutLogSet).where(
            WorkoutLogSet.user_id == user_id,
            WorkoutLogSet.local_date == entry.local_date,
            WorkoutLogSet.exercise_id == entry.exercise_id,
        ))
        session.add_all([
            WorkoutLogSet(
                user_id=user_id,
                local_date=entry.local_date,
                exercise_id=entry.exercise_id,
                set_number=set_number,
                repetitions=logged_set.repetitions,
                hold_seconds=logged_set.hold_seconds,
            )
            for set_number, logged_set in enumerate(entry.sets, start=1)
        ])
    return entry


def list_recent_workout_logs(user_id: UUID) -> tuple[WorkoutLogDetails, ...]:
    """Return at most 20 complete owner/date/exercise records, newest first."""
    with session_scope() as session:
        keys = tuple((row.local_date, row.exercise_id) for row in session.execute(
            select(WorkoutLogSet.local_date, WorkoutLogSet.exercise_id)
            .where(WorkoutLogSet.user_id == user_id)
            .group_by(WorkoutLogSet.local_date, WorkoutLogSet.exercise_id)
            .order_by(WorkoutLogSet.local_date.desc(), WorkoutLogSet.exercise_id)
            .limit(MAX_RECENT_WORKOUT_LOGS)
        ).all())
        if not keys:
            return ()
        rows = session.scalars(
            select(WorkoutLogSet)
            .where(WorkoutLogSet.user_id == user_id,
                   tuple_(WorkoutLogSet.local_date, WorkoutLogSet.exercise_id).in_(keys))
            .order_by(WorkoutLogSet.local_date.desc(), WorkoutLogSet.exercise_id,
                      WorkoutLogSet.set_number)
        ).all()
        grouped: dict[tuple[date, str], list[LoggedWorkoutSet]] = {}
        for row in rows:
            grouped.setdefault((row.local_date, row.exercise_id), []).append(
                LoggedWorkoutSet(row.repetitions, row.hold_seconds)
            )
        return tuple(
            WorkoutLogDetails(local_date, exercise_id, tuple(grouped[(local_date, exercise_id)]))
            for local_date, exercise_id in keys
        )
