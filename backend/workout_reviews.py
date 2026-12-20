"""Read a complete owner-local workout week from PostgreSQL."""

from datetime import datetime, timedelta, timezone
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import select

from backend.database import session_scope
from backend.models import Profile, WorkoutExperience, WorkoutLogSet
from backend.services.exercise_prescriptions import REVIEWED_IDENTITIES
from backend.services.workout_experiences import WorkoutExperienceDetails
from backend.services.workout_logs import MAX_WORKOUT_SETS, LoggedWorkoutSet, WorkoutLogDetails
from backend.services.workout_review import WorkoutWeekSummary, summarize_workout_week


MAX_WEEK_SET_ROWS = 7 * len(REVIEWED_IDENTITIES) * MAX_WORKOUT_SETS


class WorkoutReviewLimitExceeded(ValueError):
    """The stored week exceeds the supported observation bound."""


def read_workout_review(user_id: UUID, now_utc: datetime | None = None) -> WorkoutWeekSummary | None:
    """Read all current-week observations under the same profile lock as writers."""
    if now_utc is None:
        now_utc = datetime.now(timezone.utc)
    if type(now_utc) is not datetime or now_utc.utcoffset() != timedelta(0):
        raise ValueError("An aware UTC clock is required.")

    with session_scope() as session:
        profile = session.scalar(select(Profile).where(Profile.user_id == user_id).with_for_update(read=True))
        if profile is None:
            return None
        today = now_utc.astimezone(ZoneInfo(profile.timezone)).date()
        monday = today - timedelta(days=today.weekday())
        rows = session.execute(select(
            WorkoutLogSet.local_date, WorkoutLogSet.exercise_id, WorkoutLogSet.set_number,
            WorkoutLogSet.repetitions, WorkoutLogSet.hold_seconds,
        ).where(WorkoutLogSet.user_id == user_id, WorkoutLogSet.local_date >= monday,
                WorkoutLogSet.local_date <= today)
            .order_by(WorkoutLogSet.local_date, WorkoutLogSet.exercise_id, WorkoutLogSet.set_number)
            .limit(MAX_WEEK_SET_ROWS + 1)).all()
        reports = session.execute(select(
            WorkoutExperience.local_date, WorkoutExperience.difficulty, WorkoutExperience.fatigue,
        ).where(WorkoutExperience.user_id == user_id, WorkoutExperience.local_date >= monday,
                WorkoutExperience.local_date <= today)
            .order_by(WorkoutExperience.local_date).limit(8)).all()
        if len(rows) > MAX_WEEK_SET_ROWS or len(reports) > 7:
            raise WorkoutReviewLimitExceeded("The weekly workout review exceeds its supported limit.")

        grouped = {}
        for row in rows:
            sets = grouped.setdefault((row.local_date, row.exercise_id), [])
            if row.set_number != len(sets) + 1 or len(sets) >= MAX_WORKOUT_SETS:
                raise ValueError("Stored workout sets are incomplete.")
            sets.append(LoggedWorkoutSet(row.repetitions, row.hold_seconds))
        logs = tuple(WorkoutLogDetails(day, exercise_id, tuple(sets))
                     for (day, exercise_id), sets in grouped.items())
        experiences = tuple(WorkoutExperienceDetails(row.local_date, row.difficulty, row.fatigue) for row in reports)
        return summarize_workout_week(today, logs, experiences)
