"""Read current-week observation dates for one authenticated owner."""

from datetime import datetime, timedelta, timezone
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import select

from backend.database import session_scope
from backend.models import MealLog, Profile, SleepEntry, WeightEntry, WorkoutExperience, WorkoutLogSet
from backend.services.weight_entries import WeightEntryDetails
from backend.services.weekly_evidence import WeeklyEvidence, summarize_weekly_evidence


def read_weekly_evidence(user_id: UUID, now_utc: datetime | None = None) -> WeeklyEvidence | None:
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

        def dates_for(model):
            return tuple(session.scalars(select(model.local_date).where(
                model.user_id == user_id, model.local_date >= monday, model.local_date <= today,
            ).distinct().order_by(model.local_date).limit(8)).all())

        rows = session.execute(select(WeightEntry.local_date, WeightEntry.weight_kg).where(
            WeightEntry.user_id == user_id, WeightEntry.local_date >= monday, WeightEntry.local_date <= today,
        ).order_by(WeightEntry.local_date).limit(8)).all()
        weights = tuple(WeightEntryDetails(row.local_date, row.weight_kg) for row in rows)
        return summarize_weekly_evidence(today, weights, dates_for(MealLog), dates_for(WorkoutLogSet),
                                         dates_for(WorkoutExperience), dates_for(SleepEntry))
