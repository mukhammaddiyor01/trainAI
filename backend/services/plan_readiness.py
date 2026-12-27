"""Combine source and content reviews before creating a plan proposal."""

from dataclasses import dataclass
from math import fsum, isfinite
from uuid import UUID

from backend.services.assisted_pullup_capability import AssistedPullupCapabilityDetails
from backend.services.catalogs import ExerciseDetails, FoodDetails
from backend.services.energy_preferences import EnergyPreferencesDetails
from backend.services.food_preferences import FoodPreferencesDetails
from backend.services.goals import GoalDetails
from backend.services.movement_limitations import MovementLimitationsDetails
from backend.services.plan_content import DailyPlanNutrition, PlannedDay, SessionTiming, ShoppingItem, review_weekly_plan_content
from backend.services.plan_sources import PlanTargetReference, plan_source_snapshot
from backend.services.plank_capability import PlankCapabilityDetails
from backend.services.profiles import ProfileDetails
from backend.services.training_preferences import TrainingPreferencesDetails


@dataclass(frozen=True)
class ReadinessIssue:
    code: str
    weekday: int | None = None
    item_id: str | None = None


@dataclass(frozen=True)
class DailyEnergyDifference:
    weekday: int
    planned_kcal: float | None
    difference_kcal: float | None


@dataclass(frozen=True)
class WeeklyEnergyComparison:
    known_days: int
    target_kcal: float
    planned_kcal: float | None
    difference_kcal: float | None
    mean_absolute_daily_difference_kcal: float | None


def compare_weekly_energy(
    days: tuple[DailyEnergyDifference, ...], daily_target: float,
) -> WeeklyEnergyComparison:
    """Compare a complete week without treating unknown days as zero."""
    if (type(daily_target) not in (int, float) or not isfinite(daily_target)
            or daily_target <= 0 or type(days) is not tuple or len(days) != 7
            or any(type(day) is not DailyEnergyDifference for day in days)
            or any(type(day.weekday) is not int for day in days)
            or {day.weekday for day in days} != set(range(1, 8))):
        raise ValueError("Provide a positive target and seven distinct weekdays.")
    for day in days:
        if day.planned_kcal is None:
            if day.difference_kcal is not None:
                raise ValueError("Unknown planned energy must have an unknown difference.")
        elif (type(day.planned_kcal) not in (int, float) or not isfinite(day.planned_kcal)
              or day.planned_kcal < 0 or type(day.difference_kcal) not in (int, float)
              or not isfinite(day.difference_kcal)
              or day.difference_kcal != day.planned_kcal - daily_target):
            raise ValueError("Provide consistent finite daily energy values.")
    known = tuple(day for day in days if day.planned_kcal is not None)
    weekly_target = daily_target * 7
    if len(known) != 7:
        return WeeklyEnergyComparison(len(known), weekly_target, None, None, None)
    planned = fsum(day.planned_kcal for day in known)
    delta = fsum(day.difference_kcal for day in known)
    mean_absolute = fsum(abs(day.difference_kcal) for day in known) / 7
    return WeeklyEnergyComparison(7, weekly_target, planned, delta, mean_absolute)


@dataclass(frozen=True)
class NutrientCoverage:
    nutrient: str
    known_days: int
    weekly_grams: float | None


def summarize_weekly_macronutrients(days: tuple[DailyPlanNutrition, ...]) -> tuple[NutrientCoverage, ...]:
    """Sum complete weeks per nutrient, keeping missing values distinct from zero."""
    if (type(days) is not tuple or len(days) != 7
            or any(type(day) is not DailyPlanNutrition or type(day.weekday) is not int for day in days)
            or {day.weekday for day in days} != set(range(1, 8))):
        raise ValueError("Provide seven distinct nutrition days.")
    result = []
    for name in ("protein_g", "fat_g", "carbohydrate_g"):
        values = [getattr(day, name) for day in days if getattr(day, name) is not None]
        if any(type(value) not in (int, float) or not isfinite(value) or value < 0 for value in values):
            raise ValueError("Provide finite nonnegative nutrient values.")
        result.append(NutrientCoverage(name, len(values), fsum(values) if len(values) == 7 else None))
    return tuple(result)


@dataclass(frozen=True)
class PlanReadinessReview:
    owner_id: UUID
    source_digest: str
    content_digest: str
    energy_differences: tuple[DailyEnergyDifference, ...]
    weekly_energy: WeeklyEnergyComparison
    macronutrients: tuple[NutrientCoverage, ...]
    session_timing: tuple[SessionTiming, ...]
    shopping_items: tuple[ShoppingItem, ...]
    issues: tuple[ReadinessIssue, ...]

    @property
    def ready_for_proposal(self) -> bool:
        return not self.issues


def review_plan_readiness(
    owner_id: UUID, days: tuple[PlannedDay, ...], profile: ProfileDetails, goal: GoalDetails,
    training: TrainingPreferencesDetails, food: FoodPreferencesDetails, energy: EnergyPreferencesDetails,
    movement: MovementLimitationsDetails, target: PlanTargetReference,
    exercises: tuple[ExerciseDetails, ...], foods: tuple[FoodDetails, ...],
    plank: PlankCapabilityDetails | None = None, assisted_pullup: AssistedPullupCapabilityDetails | None = None,
) -> PlanReadinessReview:
    """Review a draft against the same validated inputs used for its source digest."""
    source = plan_source_snapshot(owner_id, profile, goal, training, food, energy, movement, target,
                                  exercises, foods, plank, assisted_pullup)
    content = review_weekly_plan_content(days, training, food, movement, exercises, foods, plank)
    issues = [ReadinessIssue(item.code, item.weekday, item.item_id) for item in content.selection_issues]
    differences = []
    for day in content.daily_nutrition:
        difference = None if day.energy_kcal is None else day.energy_kcal - target.kcal_per_day
        differences.append(DailyEnergyDifference(day.weekday, day.energy_kcal, difference))
        if any(value is None for value in (day.energy_kcal, day.protein_g, day.fat_g, day.carbohydrate_g)):
            issues.append(ReadinessIssue("daily_nutrients_unknown", day.weekday))

    weekly_energy = compare_weekly_energy(tuple(differences), target.kcal_per_day)

    for timing in content.session_timing:
        if timing.capacity_status in ("exceeds", "no_time_for_repetitions"):
            issues.append(ReadinessIssue("session_capacity_exhausted", timing.weekday))

    # The current catalog and policies do not establish full session duration or
    # an acceptable difference from the daily energy target.
    issues.append(ReadinessIssue("session_duration_policy_unreviewed"))
    issues.append(ReadinessIssue("nutrition_target_policy_unreviewed"))
    return PlanReadinessReview(owner_id, source.digest, content.digest, tuple(differences), weekly_energy,
                               summarize_weekly_macronutrients(content.daily_nutrition), content.session_timing, content.shopping_items, tuple(issues))
