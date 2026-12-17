"""Owner-scoped storage for manually reported meals."""
from dataclasses import dataclass
from datetime import datetime, time, timedelta, timezone
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy import delete, select

from backend.catalogs import load_foods
from backend.database import session_scope
from backend.models import MealLog, MealLogPortion, Profile
from backend.services.meal_logs import MealLogDetails, validate_meal_log


class MealProfileRequired(ValueError):
    pass


class MealNotFound(ValueError):
    pass


@dataclass(frozen=True)
class SavedMeal:
    id: UUID
    details: MealLogDetails


def save_meal_log(user_id, local_date, local_time, portions, meal_id=None, now_utc=None):
    if now_utc is None:
        now_utc = datetime.now(timezone.utc)
    if type(now_utc) is not datetime or now_utc.utcoffset() != timedelta(0):
        raise ValueError("An aware UTC clock is required.")
    foods = load_foods()
    with session_scope() as session:
        profile = session.scalar(select(Profile).where(Profile.user_id == user_id).with_for_update())
        if profile is None:
            raise MealProfileRequired("Save a profile before recording meals.")
        today = now_utc.astimezone(ZoneInfo(profile.timezone)).date()
        details = validate_meal_log(local_date, local_time, portions, foods, today)
        if meal_id is None:
            meal = MealLog(user_id=user_id)
            session.add(meal)
        else:
            meal = session.scalar(select(MealLog).where(MealLog.id == meal_id, MealLog.user_id == user_id))
            if meal is None:
                raise MealNotFound("Meal report not found.")
        meal.local_date = details.local_date
        meal.local_minute = local_time.hour * 60 + local_time.minute
        session.flush()
        session.execute(delete(MealLogPortion).where(MealLogPortion.meal_id == meal.id))
        for position, portion in enumerate(details.nutrition.portions, 1):
            session.add(MealLogPortion(meal_id=meal.id, position=position, food_id=portion.food_id, grams=portion.grams))
        result = SavedMeal(meal.id, details)
    return result


def list_recent_meal_logs(user_id: UUID) -> tuple[SavedMeal, ...]:
    foods = load_foods()
    from datetime import date
    with session_scope() as session:
        meals = session.scalars(select(MealLog).where(MealLog.user_id == user_id)
            .order_by(MealLog.local_date.desc(), MealLog.local_minute.desc(), MealLog.id.desc()).limit(30)).all()
        if not meals:
            return ()
        portions = session.scalars(select(MealLogPortion).where(MealLogPortion.meal_id.in_([m.id for m in meals]))
                                   .order_by(MealLogPortion.position)).all()
        grouped = {meal.id: [] for meal in meals}
        for portion in portions:
            grouped[portion.meal_id].append((portion.food_id, portion.grams))
        return tuple(SavedMeal(meal.id, validate_meal_log(meal.local_date,
            time(*divmod(meal.local_minute, 60)), grouped[meal.id], foods, meal.local_date)) for meal in meals)
