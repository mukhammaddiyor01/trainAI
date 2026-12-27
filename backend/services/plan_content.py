"""Validate the structure of an explicit weekly plan and report selection blockers."""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from math import fsum
from typing import Literal

from backend.services.catalog_use import (
    exercise_by_id, exercise_selection_blockers, food_by_id, food_selection_blockers, nutrition_for_portions,
)
from backend.services.catalogs import ExerciseDetails, FoodDetails
from backend.services.exercise_prescriptions import reviewed_exercise_dose
from backend.services.food_preferences import FoodPreferencesDetails, validate_food_preferences
from backend.services.movement_limitations import MovementLimitationsDetails, validate_movement_limitations
from backend.services.plan_sources import validated_plan_catalogs
from backend.services.plank_capability import PlankCapabilityDetails
from backend.services.training_preferences import TrainingPreferencesDetails, validate_training_preferences
from backend.services.workout_logs import MAX_HOLD_SECONDS_PER_SET, MAX_REPETITIONS_PER_SET, MAX_WORKOUT_SETS
from backend.services.workout_schedule import strength_day_pairs

PLAN_CONTENT_FORMAT = "weekly-plan-content-v1"


@dataclass(frozen=True)
class PlannedExercise:
    exercise_id: str
    sets: int
    repetitions: int | None
    hold_seconds: int | None
    rest_seconds: int
    recovery: str


@dataclass(frozen=True)
class PlannedPortion:
    food_id: str
    grams: float


@dataclass(frozen=True)
class PlannedMeal:
    local_time: str
    portions: tuple[PlannedPortion, ...]


@dataclass(frozen=True)
class PlannedDay:
    weekday: int
    exercises: tuple[PlannedExercise, ...]
    meals: tuple[PlannedMeal, ...]


@dataclass(frozen=True)
class PlanContentIssue:
    weekday: int
    item_id: str
    code: str


@dataclass(frozen=True)
class DailyPlanNutrition:
    weekday: int
    energy_kcal: float | None
    protein_g: float | None
    fat_g: float | None
    carbohydrate_g: float | None


@dataclass(frozen=True)
class SessionTiming:
    weekday: int
    available_seconds: int
    known_seconds: int
    has_untimed_repetitions: bool

    @property
    def seconds_after_known_work(self) -> int:
        return self.available_seconds - self.known_seconds

    @property
    def capacity_status(self) -> Literal["exceeds", "no_time_for_repetitions", "unresolved", "known_work_fits"]:
        """Compare only measured work and rest. Transitions remain unmeasured."""
        remaining = self.seconds_after_known_work
        if remaining < 0:
            return "exceeds"
        if self.has_untimed_repetitions:
            return "no_time_for_repetitions" if remaining == 0 else "unresolved"
        return "known_work_fits"


@dataclass(frozen=True)
class ShoppingItem:
    food_id: str
    preparation_state: str
    grams: float


@dataclass(frozen=True)
class PlanContentReview:
    days: tuple[PlannedDay, ...]
    digest: str
    selection_issues: tuple[PlanContentIssue, ...]
    daily_nutrition: tuple[DailyPlanNutrition, ...]
    session_timing: tuple[SessionTiming, ...]
    shopping_items: tuple[ShoppingItem, ...]


def review_weekly_plan_content(
    days: tuple[PlannedDay, ...], training: TrainingPreferencesDetails, food: FoodPreferencesDetails,
    movement: MovementLimitationsDetails, exercises: tuple[ExerciseDetails, ...], foods: tuple[FoodDetails, ...],
    plank: PlankCapabilityDetails | None = None,
) -> PlanContentReview:
    """Review an explicit draft against loaded catalogs and saved preferences."""
    if (type(training) is not TrainingPreferencesDetails or type(food) is not FoodPreferencesDetails
            or type(movement) is not MovementLimitationsDetails):
        raise ValueError("Provide validated training, food, and movement preferences.")
    training = validate_training_preferences(training.experience, training.activity, training.equipment,
                                             training.weekdays, training.session_minutes)
    food = validate_food_preferences(food.diet, food.allergy_status, food.allergies, food.budget_level,
                                     food.prep_minutes, food.meal_times)
    movement = validate_movement_limitations(movement.status)
    if type(days) is not tuple or len(days) != 7 or any(type(day) is not PlannedDay for day in days):
        raise ValueError("Provide all seven days of the week.")
    if any(type(day.weekday) is not int or not 1 <= day.weekday <= 7 for day in days):
        raise ValueError("Use Monday-based weekdays from 1 to 7.")
    if len({day.weekday for day in days}) != 7:
        raise ValueError("Each weekday must appear once.")
    exercises, foods = validated_plan_catalogs(exercises, foods)

    ordered = tuple(sorted(days, key=lambda day: day.weekday))
    if any(type(day.exercises) is not tuple or type(day.meals) is not tuple for day in ordered):
        raise ValueError("Provide explicit exercise and meal lists for each day.")
    workout_days = tuple(day.weekday for day in ordered if day.exercises)
    if workout_days not in strength_day_pairs(training):
        raise ValueError("Choose two available strength days with a recovery day between them.")

    issues = []
    nutrition = []
    timing = []
    shopping_grams = {}
    normalized = []
    for day in ordered:
        if len(day.exercises) > len(exercises):
            raise ValueError("A day contains too many exercises.")
        exercise_ids = set()
        minimum_session_seconds = 0
        has_untimed_repetitions = False
        for entry in day.exercises:
            if type(entry) is not PlannedExercise:
                raise ValueError("Provide valid planned exercises.")
            exercise = exercise_by_id(exercises, entry.exercise_id)
            if exercise.id in exercise_ids:
                raise ValueError("Each exercise may appear once per day.")
            exercise_ids.add(exercise.id)
            if (type(entry.sets) is not int or not 1 <= entry.sets <= MAX_WORKOUT_SETS
                    or type(entry.rest_seconds) is not int or not 1 <= entry.rest_seconds <= training.session_minutes * 60
                    or entry.recovery != "non_consecutive_days"):
                raise ValueError("Provide bounded sets, rest, and supported recovery.")
            if exercise.force == "static":
                if (entry.repetitions is not None or type(entry.hold_seconds) is not int
                        or not 1 <= entry.hold_seconds <= MAX_HOLD_SECONDS_PER_SET):
                    raise ValueError("Static exercises require bounded hold seconds.")
                minimum_session_seconds += entry.sets * entry.hold_seconds
            elif (entry.hold_seconds is not None or type(entry.repetitions) is not int
                    or not 1 <= entry.repetitions <= MAX_REPETITIONS_PER_SET):
                raise ValueError("Dynamic exercises require bounded repetitions.")
            if exercise.force != "static":
                has_untimed_repetitions = True
            minimum_session_seconds += (entry.sets - 1) * entry.rest_seconds
            if minimum_session_seconds > training.session_minutes * 60:
                raise ValueError("The exercises exceed the available session duration.")
            blockers = exercise_selection_blockers(exercises, exercise.id, training, movement, plank)
            for code in blockers:
                issues.append(PlanContentIssue(day.weekday, exercise.id, code))
            dose = reviewed_exercise_dose(exercise)
            if dose is None:
                issues.append(PlanContentIssue(day.weekday, exercise.id, "dose_unreviewed"))
            elif (entry.sets, entry.repetitions, entry.hold_seconds, entry.rest_seconds, entry.recovery) != (
                dose.sets, None, dose.hold_seconds, dose.rest_seconds, dose.recovery,
            ):
                issues.append(PlanContentIssue(day.weekday, exercise.id, "dose_mismatch"))

        if day.exercises:
            timing.append(SessionTiming(day.weekday, training.session_minutes * 60,
                                        minimum_session_seconds, has_untimed_repetitions))

        if len(day.meals) != len(food.meal_times) or any(type(meal) is not PlannedMeal for meal in day.meals):
            raise ValueError("Provide one meal for each saved meal time.")
        if (any(type(meal.local_time) is not str for meal in day.meals)
                or {meal.local_time for meal in day.meals} != set(food.meal_times)):
            raise ValueError("Meal times must match the saved preferences.")
        meal_totals = []
        meals = []
        for meal in sorted(day.meals, key=lambda item: item.local_time):
            if (type(meal.portions) is not tuple or not 1 <= len(meal.portions) <= 50
                    or any(type(portion) is not PlannedPortion for portion in meal.portions)):
                raise ValueError("Provide bounded food portions for each meal.")
            portion_ids = set()
            for portion in meal.portions:
                item = food_by_id(foods, portion.food_id)
                if item.id in portion_ids:
                    raise ValueError("Combine repeated food portions within a meal.")
                portion_ids.add(item.id)
                for code in food_selection_blockers(item, food):
                    issues.append(PlanContentIssue(day.weekday, item.id, code))
            totals = nutrition_for_portions(foods, tuple((p.food_id, p.grams) for p in meal.portions))
            for portion in totals.portions:
                shopping_grams.setdefault((portion.food_id, portion.preparation_state), []).append(portion.grams)
            meal_totals.append(totals)
            meals.append(PlannedMeal(meal.local_time, tuple(
                PlannedPortion(p.food_id, float(p.grams)) for p in sorted(meal.portions, key=lambda p: p.food_id)
            )))
        values = []
        for field in ("energy_kcal", "protein_g", "fat_g", "carbohydrate_g"):
            amounts = [getattr(total, field) for total in meal_totals]
            values.append(None if any(value is None for value in amounts) else fsum(amounts))
        nutrition.append(DailyPlanNutrition(day.weekday, *values))
        normalized.append(PlannedDay(day.weekday, day.exercises, tuple(meals)))

    payload = {"format": PLAN_CONTENT_FORMAT, "days": [asdict(day) for day in normalized]}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    shopping = tuple(ShoppingItem(food_id, state, fsum(grams))
                     for (food_id, state), grams in sorted(shopping_grams.items()))
    return PlanContentReview(tuple(normalized), sha256(encoded).hexdigest(), tuple(dict.fromkeys(issues)),
                             tuple(nutrition), tuple(timing), shopping)
