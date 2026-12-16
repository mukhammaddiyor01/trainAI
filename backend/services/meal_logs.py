"""Validate explicit meal observations without selecting or recommending food."""

from dataclasses import dataclass
from datetime import date, time

from backend.services.catalog_use import FoodPortionTotals, nutrition_for_portions
from backend.services.catalogs import FoodDetails


class InvalidMealLog(ValueError):
    """A meal observation is outside the supported input contract."""


@dataclass(frozen=True)
class MealLogDetails:
    local_date: date
    local_time: time
    nutrition: FoodPortionTotals


def validate_meal_log(
    local_date: date, local_time: time, portions: list[tuple[str, float]] | tuple[tuple[str, float], ...],
    foods: tuple[FoodDetails, ...], today: date,
) -> MealLogDetails:
    """Validate a reported meal using explicit local time and catalog portions."""
    if type(today) is not date or type(local_date) is not date or local_date > today:
        raise InvalidMealLog("Enter a valid local date that is not in the future.")
    if (type(local_time) is not time or local_time.tzinfo is not None
            or local_time.second != 0 or local_time.microsecond != 0 or local_time.fold != 0):
        raise InvalidMealLog("Enter a local time in whole minutes.")
    try:
        nutrition = nutrition_for_portions(foods, portions)
    except ValueError:
        raise InvalidMealLog("Enter 1 to 50 known food portions with valid grams.") from None
    return MealLogDetails(local_date, local_time, nutrition)
