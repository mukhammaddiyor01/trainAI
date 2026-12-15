"""Owner-scoped persistence for explicit workout-day experience reports."""

from datetime import datetime, timedelta, timezone
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from backend.database import session_scope
from backend.models import Profile, WorkoutExperience
from backend.services.profiles import validate_profile
from backend.services.workout_experiences import (
    InvalidWorkoutExperience, WorkoutExperienceDetails, validate_workout_experience,
)


MAX_RECENT_WORKOUT_EXPERIENCES = 30


class WorkoutExperienceProfileRequired(ValueError):
    """A saved profile is needed to date a report."""


def save_workout_experience(
    user_id: UUID, details: WorkoutExperienceDetails, now_utc: datetime | None = None,
) -> WorkoutExperienceDetails:
    """Replace the owner's complete report for a date, preserving omitted answers."""
    if type(details) is not WorkoutExperienceDetails:
        raise InvalidWorkoutExperience("A workout experience report is required.")
    if now_utc is None:
        now_utc = datetime.now(timezone.utc)
    if type(now_utc) is not datetime or now_utc.utcoffset() != timedelta(0):
        raise ValueError("An aware UTC clock value is required.")
    with session_scope() as session:
        row = session.scalar(select(Profile).where(Profile.user_id == user_id).with_for_update())
        if row is None:
            raise WorkoutExperienceProfileRequired("Save a basic profile before reporting workout experience.")
        profile = validate_profile(row.age, row.height_cm, row.weight_kg, row.timezone)
        today = now_utc.astimezone(ZoneInfo(profile.timezone)).date()
        report = validate_workout_experience(details.local_date, details.difficulty, details.fatigue, today)
        statement = insert(WorkoutExperience).values(
            user_id=user_id, local_date=report.local_date, difficulty=report.difficulty, fatigue=report.fatigue,
        ).on_conflict_do_update(
            index_elements=[WorkoutExperience.user_id, WorkoutExperience.local_date],
            set_={"difficulty": report.difficulty, "fatigue": report.fatigue, "updated_at": func.now()},
        )
        session.execute(statement)
    return report


def list_recent_workout_experiences(user_id: UUID) -> tuple[WorkoutExperienceDetails, ...]:
    """Return at most 30 reports for the owner, newest local date first."""
    with session_scope() as session:
        rows = session.scalars(select(WorkoutExperience).where(WorkoutExperience.user_id == user_id)
                               .order_by(WorkoutExperience.local_date.desc())
                               .limit(MAX_RECENT_WORKOUT_EXPERIENCES)).all()
        return tuple(WorkoutExperienceDetails(row.local_date, row.difficulty, row.fatigue) for row in rows)
