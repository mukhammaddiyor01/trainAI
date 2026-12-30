"""Strict contracts for explicit weekly plan drafts and private responses."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from backend.services.plan_content import PlannedDay, PlannedExercise, PlannedMeal, PlannedPortion
from backend.services.plan_revision_reasons import PlanChangeKey, PlanChangeReason


class PlanContract(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)


class ExerciseEntry(PlanContract):
    exercise_id: str = Field(min_length=1, max_length=100, pattern=r"^exercise-[a-z0-9]+(?:-[a-z0-9]+)*$")
    sets: int = Field(ge=1, le=20)
    repetitions: int | None = Field(ge=1, le=100)
    hold_seconds: int | None = Field(ge=1, le=600)
    rest_seconds: int = Field(ge=1, le=10800)
    recovery: Literal["non_consecutive_days"]


class PortionEntry(PlanContract):
    food_id: str = Field(min_length=1, max_length=80, pattern=r"^food-fdc-[0-9]+$")
    grams: float = Field(gt=0, le=10000, allow_inf_nan=False)


class MealEntry(PlanContract):
    local_time: str = Field(pattern=r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")
    portions: list[PortionEntry] = Field(min_length=1, max_length=50)


class DayEntry(PlanContract):
    weekday: int = Field(ge=1, le=7)
    exercises: list[ExerciseEntry] = Field(max_length=20)
    meals: list[MealEntry] = Field(min_length=1, max_length=8)

    def to_day(self) -> PlannedDay:
        return PlannedDay(self.weekday, tuple(PlannedExercise(**item.model_dump()) for item in self.exercises),
                          tuple(PlannedMeal(meal.local_time, tuple(PlannedPortion(**p.model_dump())
                                for p in meal.portions)) for meal in self.meals))


class ChangeReasonEntry(PlanContract):
    weekday: int = Field(ge=1, le=7)
    kind: Literal["exercise", "exercise_order", "meal"]
    item_id: str = Field(max_length=100)
    explanation: str = Field(min_length=1, max_length=240)

    def to_reason(self) -> PlanChangeReason:
        return PlanChangeReason(PlanChangeKey(self.weekday, self.kind, self.item_id), self.explanation)


class WeeklyProposalInput(PlanContract):
    days: list[DayEntry] = Field(min_length=7, max_length=7)
    reasons: list[ChangeReasonEntry] = Field(max_length=399)
    expected_base_version_id: str | None = Field(
        default=None, pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    )


class WeeklyProposalResponse(PlanContract):
    proposal_id: UUID
    base_version_id: UUID | None
    status: Literal["pending", "approved"]


class WeeklyVersionResponse(PlanContract):
    version_id: UUID
    proposal_id: UUID
    version: int = Field(ge=1)
    status: Literal["active", "superseded"]


class WeeklyVersionListResponse(PlanContract):
    items: list[WeeklyVersionResponse] = Field(max_length=20)


class WeeklyPlanDayResponse(PlanContract):
    day: DayEntry
    reasons: list[ChangeReasonEntry] = Field(max_length=29)


class WeeklyDraftReviewInput(PlanContract):
    days: list[DayEntry] = Field(min_length=7, max_length=7)


class DraftIssueCount(PlanContract):
    code: str = Field(min_length=1, max_length=80, pattern=r"^[a-z_]+$")
    count: int = Field(ge=1, le=10000)


class DraftEnergyDay(PlanContract):
    weekday: int = Field(ge=1, le=7)
    planned_kcal: float | None
    difference_kcal: float | None


class DraftSessionTiming(PlanContract):
    weekday: int = Field(ge=1, le=7)
    available_seconds: int = Field(ge=1)
    known_seconds: int = Field(ge=0)
    remaining_seconds: int
    has_untimed_repetitions: bool
    capacity_status: Literal["exceeds", "no_time_for_repetitions", "unresolved", "known_work_fits"]


class DraftWeeklyEnergy(PlanContract):
    known_days: int = Field(ge=0, le=7)
    target_kcal: float = Field(gt=0)
    planned_kcal: float | None
    difference_kcal: float | None
    mean_absolute_daily_difference_kcal: float | None


class DraftNutrientCoverage(PlanContract):
    nutrient: Literal["protein_g", "fat_g", "carbohydrate_g"]
    known_days: int = Field(ge=0, le=7)
    weekly_grams: float | None


class DraftShoppingItem(PlanContract):
    food_id: str = Field(min_length=1, max_length=80, pattern=r"^food-fdc-[0-9]+$")
    preparation_state: str = Field(min_length=1, max_length=40)
    grams: float = Field(gt=0, allow_inf_nan=False)


class DraftReasonKey(PlanContract):
    weekday: int = Field(ge=1, le=7)
    kind: Literal["exercise", "exercise_order", "meal"]
    item_id: str = Field(max_length=100)


class DraftChangeDetail(DraftReasonKey):
    change_type: Literal["added", "removed", "updated"]
    before: str | None = Field(max_length=150)
    after: str | None = Field(max_length=150)


class WeeklyDraftReviewResponse(PlanContract):
    ready_for_proposal: bool
    issues: list[DraftIssueCount] = Field(max_length=100)
    energy: list[DraftEnergyDay] = Field(min_length=7, max_length=7)
    session_timing: list[DraftSessionTiming] = Field(max_length=2)
    weekly_energy: DraftWeeklyEnergy
    macronutrients: list[DraftNutrientCoverage] = Field(min_length=3, max_length=3)
    shopping_items: list[DraftShoppingItem] = Field(max_length=100)
    base_version_id: UUID | None
    required_reasons: list[DraftReasonKey] = Field(max_length=399)
    change_details: list[DraftChangeDetail] = Field(max_length=50)
    details_truncated: bool
