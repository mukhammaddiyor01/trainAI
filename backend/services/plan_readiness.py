"""Combine source and content reviews before creating a plan proposal."""

from dataclasses import dataclass
from math import fsum
from uuid import UUID

from backend.services.assisted_pullup_capability import AssistedPullupCapabilityDetails
from backend.services.catalogs import ExerciseDetails, FoodDetails
from backend.services.energy_preferences import EnergyPreferencesDetails
from backend.services.food_preferences import FoodPreferencesDetails
from backend.services.goals import GoalDetails
from backend.services.movement_limitations import MovementLimitationsDetails
from backend.services.plan_content import PlannedDay, SessionTiming, ShoppingItem, review_weekly_plan_content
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


@dataclass(frozen=True)
class PlanReadinessReview:
    owner_id: UUID
    source_digest: str
    content_digest: str
    energy_differences: tuple[DailyEnergyDifference, ...]
    weekly_energy: WeeklyEnergyComparison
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

    known = [day for day in differences if day.difference_kcal is not None]
    weekly_target = target.kcal_per_day * len(differences)
    if len(known) == len(differences):
        planned = fsum(day.planned_kcal for day in known)
        delta = fsum(day.difference_kcal for day in known)
        mean_absolute = fsum(abs(day.difference_kcal) for day in known) / len(known)
    else:
        planned = delta = mean_absolute = None
    weekly_energy = WeeklyEnergyComparison(len(known), weekly_target, planned, delta, mean_absolute)

    for timing in content.session_timing:
        if timing.capacity_status in ("exceeds", "no_time_for_repetitions"):
            issues.append(ReadinessIssue("session_capacity_exhausted", timing.weekday))

    # The current catalog and policies do not establish full session duration or
    # an acceptable difference from the daily energy target.
    issues.append(ReadinessIssue("session_duration_policy_unreviewed"))
    issues.append(ReadinessIssue("nutrition_target_policy_unreviewed"))
    return PlanReadinessReview(owner_id, source.digest, content.digest, tuple(differences), weekly_energy,
                               content.session_timing, content.shopping_items, tuple(issues))
