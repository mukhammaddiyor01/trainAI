"""Summarize explicitly logged meals in the current local week."""
from dataclasses import dataclass
from datetime import date, timedelta
from math import fsum, isfinite

from backend.services.meal_logs import MealLogDetails

MAX_WEEK_MEALS = 350


@dataclass(frozen=True)
class MealWeekSummary:
    week_start: date
    week_end: date
    recorded_dates: int
    recorded_meals: int
    energy_kcal: float | None
    protein_g: float | None
    fat_g: float | None
    carbohydrate_g: float | None


def summarize_meal_week(today: date, meals: tuple[MealLogDetails, ...]) -> MealWeekSummary:
    if type(today) is not date or type(meals) is not tuple or len(meals) > MAX_WEEK_MEALS:
        raise ValueError("Provide a bounded local-week meal review.")
    start = today - timedelta(days=today.weekday())
    for meal in meals:
        if (type(meal) is not MealLogDetails or type(meal.local_date) is not date
                or not start <= meal.local_date <= today):
            raise ValueError("Provide meals from the current local week.")
    totals = []
    for field in ("energy_kcal", "protein_g", "fat_g", "carbohydrate_g"):
        values = [getattr(meal.nutrition, field) for meal in meals]
        if any(value is not None and (type(value) not in (int, float) or not isfinite(value) or value < 0)
               for value in values):
            raise ValueError("Provide valid reported nutrient totals.")
        totals.append(None if not values or any(value is None for value in values) else fsum(values))
    return MealWeekSummary(start, start + timedelta(days=6), len({m.local_date for m in meals}), len(meals), *totals)
