"""Strict HTTP contracts; secrets never belong in public response models."""

from datetime import date, datetime
from uuid import UUID
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator

from backend.services.accounts import MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH, validate_password


class Credentials(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    username: str = Field(min_length=3, max_length=128)
    password: SecretStr = Field(min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH)

    @field_validator("password")
    @classmethod
    def valid_password_text(cls, value: SecretStr) -> SecretStr:
        password = value.get_secret_value()
        validate_password(password)
        try:
            password.encode("utf-8")
        except UnicodeError:
            raise ValueError("Use valid text for the password.") from None
        return value


class AccountResponse(BaseModel):
    # Ignore accidental extra fields so credentials cannot cross this boundary.
    model_config = ConfigDict(extra="ignore")

    user_id: UUID
    username: str = Field(min_length=3, max_length=32, pattern=r"^[a-z0-9_]+$")


class ProfileInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    age: int = Field(ge=18, le=120)
    height_cm: float = Field(ge=50, le=300, allow_inf_nan=False)
    weight_kg: float = Field(ge=20, le=500, allow_inf_nan=False)
    timezone: str = Field(min_length=1, max_length=64)


class ProfileResponse(ProfileInput):
    """An explicit four-field response without owner IDs or internal metadata."""


class WeightEntryInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    local_date: str = Field(min_length=10, max_length=10, pattern=r"^\d{4}-\d{2}-\d{2}$")
    weight_kg: float = Field(ge=20, le=500, allow_inf_nan=False)

    @field_validator("local_date")
    @classmethod
    def valid_calendar_date(cls, value: str) -> str:
        try:
            date.fromisoformat(value)
        except ValueError:
            raise ValueError("Enter a valid calendar date.") from None
        return value


class WeightEntryResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    local_date: date
    weight_kg: float = Field(ge=20, le=500, allow_inf_nan=False)


class WeightEntryListResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    items: list[WeightEntryResponse] = Field(max_length=30)


class SleepEntryInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    local_date: str = Field(min_length=10, max_length=10, pattern=r"^\d{4}-\d{2}-\d{2}$")
    sleep_minutes: int = Field(ge=0, le=1440)

    @field_validator("local_date")
    @classmethod
    def valid_calendar_date(cls, value: str) -> str:
        try:
            date.fromisoformat(value)
        except ValueError:
            raise ValueError("Enter a valid calendar date.") from None
        return value


class SleepEntryResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    local_date: date
    sleep_minutes: int = Field(ge=0, le=1440)


class SleepEntryListResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    items: list[SleepEntryResponse] = Field(max_length=30)


class SleepWeekResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    week_start: date
    week_end: date
    through_date: date
    recorded_dates: int = Field(ge=0, le=7)
    unrecorded_dates: int = Field(ge=0, le=7)
    total_minutes: int | None = Field(ge=0, le=10080)
    average_minutes: float | None = Field(ge=0, le=1440, allow_inf_nan=False)


class DateCoverageResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    recorded_dates: int = Field(ge=0, le=7)
    unrecorded_dates: int = Field(ge=0, le=7)


class WeeklyEvidenceResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    week_start: date
    through_date: date
    elapsed_dates: int = Field(ge=1, le=7)
    weight: DateCoverageResponse
    meal: DateCoverageResponse
    workout: DateCoverageResponse
    experience: DateCoverageResponse
    sleep: DateCoverageResponse
    observed_weight_change_kg: float | None = Field(ge=-480, le=480, allow_inf_nan=False)


class MealEnergyComparisonResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
    target_version: int = Field(ge=1)
    current_target_kcal: float = Field(gt=0, allow_inf_nan=False)
    recorded_average_kcal: float | None = Field(ge=0, allow_inf_nan=False)
    difference_kcal: float | None = Field(allow_inf_nan=False)


class ExerciseWeekResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
    exercise_id: str = Field(min_length=1, max_length=80, pattern=r"^[a-z0-9_-]+$")
    recorded_dates: int = Field(ge=1, le=7)
    completed_sets: int = Field(ge=1, le=140)
    repetitions: int | None = Field(ge=1, le=14000)
    hold_seconds: int | None = Field(ge=1, le=84000)


class DifficultyCountsResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
    easy: int = Field(ge=0, le=7)
    moderate: int = Field(ge=0, le=7)
    hard: int = Field(ge=0, le=7)
    unsure: int = Field(ge=0, le=7)


class FatigueCountsResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
    low: int = Field(ge=0, le=7)
    moderate: int = Field(ge=0, le=7)
    high: int = Field(ge=0, le=7)
    unsure: int = Field(ge=0, le=7)


class WorkoutWeekResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
    week_start: date
    week_end: date
    workout_dates: int = Field(ge=0, le=7)
    exercise_records: int = Field(ge=0, le=49)
    completed_sets: int = Field(ge=0, le=980)
    exercises: list[ExerciseWeekResponse] = Field(max_length=7)
    experience_dates: int = Field(ge=0, le=7)
    difficulty_counts: DifficultyCountsResponse
    fatigue_counts: FatigueCountsResponse
    omitted_difficulty: int = Field(ge=0, le=7)
    omitted_fatigue: int = Field(ge=0, le=7)


class MealWeekResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
    week_start: date
    week_end: date
    recorded_dates: int = Field(ge=0, le=7)
    recorded_meals: int = Field(ge=0, le=350)
    energy_kcal: float | None = Field(ge=0, allow_inf_nan=False)
    protein_g: float | None = Field(ge=0, allow_inf_nan=False)
    fat_g: float | None = Field(ge=0, allow_inf_nan=False)
    carbohydrate_g: float | None = Field(ge=0, allow_inf_nan=False)
    energy_comparison: MealEnergyComparisonResponse | None = None


class MealPortionInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
    food_id: str = Field(min_length=1, max_length=80, pattern=r"^food-fdc-[0-9]+$")
    grams: float = Field(gt=0, le=10000, allow_inf_nan=False)


class MealLogInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
    local_date: str = Field(min_length=10, max_length=10, pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
    local_time: str = Field(min_length=5, max_length=5, pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
    portions: list[MealPortionInput] = Field(min_length=1, max_length=50)

    @field_validator("local_date")
    @classmethod
    def valid_calendar_date(cls, value: str) -> str:
        date.fromisoformat(value)
        return value


class MealPortionResponse(MealPortionInput):
    preparation_state: str
    energy_kcal: float | None
    protein_g: float | None
    fat_g: float | None
    carbohydrate_g: float | None


class MealLogResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
    id: UUID
    local_date: date
    local_time: str
    portions: list[MealPortionResponse] = Field(min_length=1, max_length=50)
    energy_kcal: float | None
    protein_g: float | None
    fat_g: float | None
    carbohydrate_g: float | None


class MealLogListResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)
    items: list[MealLogResponse] = Field(max_length=30)


class WorkoutExperienceInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    local_date: str = Field(min_length=10, max_length=10, pattern=r"^\d{4}-\d{2}-\d{2}$")
    difficulty: Literal["easy", "moderate", "hard", "unsure"] | None = None
    fatigue: Literal["low", "moderate", "high", "unsure"] | None = None

    @field_validator("local_date")
    @classmethod
    def valid_calendar_date(cls, value: str) -> str:
        try:
            date.fromisoformat(value)
        except ValueError:
            raise ValueError("Enter a valid calendar date.") from None
        return value


class WorkoutExperienceResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    local_date: date
    difficulty: Literal["easy", "moderate", "hard", "unsure"] | None
    fatigue: Literal["low", "moderate", "high", "unsure"] | None


class WorkoutExperienceListResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    items: list[WorkoutExperienceResponse] = Field(max_length=30)


class WorkoutLogSetPayload(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    repetitions: int | None = Field(ge=1, le=100)
    hold_seconds: int | None = Field(ge=1, le=600)


class WorkoutLogInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    local_date: str = Field(min_length=10, max_length=10, pattern=r"^\d{4}-\d{2}-\d{2}$")
    exercise_id: str = Field(min_length=1, max_length=80, pattern=r"^[a-z0-9_-]+$")
    sets: list[WorkoutLogSetPayload] = Field(min_length=1, max_length=20)

    @field_validator("local_date")
    @classmethod
    def valid_calendar_date(cls, value: str) -> str:
        try:
            date.fromisoformat(value)
        except ValueError:
            raise ValueError("Enter a valid calendar date.") from None
        return value


class WorkoutLogSetResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    repetitions: int | None = Field(ge=1, le=100)
    hold_seconds: int | None = Field(ge=1, le=600)


class WorkoutLogResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    local_date: date
    exercise_id: str = Field(min_length=1, max_length=80, pattern=r"^[a-z0-9_-]+$")
    sets: list[WorkoutLogSetResponse] = Field(min_length=1, max_length=20)


class WorkoutLogListResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    items: list[WorkoutLogResponse] = Field(max_length=20)


class WeeklyWeightResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    week_start: date
    week_end: date
    observed_dates: int = Field(ge=0, le=7)
    first: WeightEntryResponse | None
    last: WeightEntryResponse | None
    observed_change_kg: float | None = Field(allow_inf_nan=False)


class WeightReviewResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    weeks: list[WeeklyWeightResponse] = Field(min_length=5, max_length=5)


class GoalInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    direction: Literal["gain", "lose", "maintain"]
    target_weight_kg: float | None = Field(default=None, ge=20, le=500, allow_inf_nan=False)


class GoalResponse(GoalInput):
    starting_weight_kg: float = Field(ge=20, le=500, allow_inf_nan=False)


class TrainingPreferencesInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    experience: Literal["beginner", "intermediate", "advanced"]
    activity: Literal["mostly_seated", "lightly_active", "moderately_active", "very_active"]
    equipment: list[Literal["dumbbells", "barbell", "resistance_bands", "bench", "pull_up_bar", "cable_machine", "weight_machines"]] = Field(max_length=7)
    weekdays: list[int] = Field(min_length=1, max_length=7)
    session_minutes: int = Field(ge=10, le=180)


class TrainingPreferencesResponse(TrainingPreferencesInput):
    """Only the five preference fields; no ownership or storage internals."""


class MovementLimitationsInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    status: Literal["unsure", "none_reported", "needs_adaptation"]


class MovementLimitationsResponse(MovementLimitationsInput):
    """Only the explicit self-report; no owner or health-history fields."""


class PlankCapabilityInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    answer: Literal["can_hold_with_control", "cannot_hold", "pain_or_discomfort", "unsure"]


class PlankCapabilityResponse(PlankCapabilityInput):
    """Only the explicit functional self-report; not observed form or clearance."""


class AssistedPullupCapabilityInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    answer: Literal[
        "prior_controlled_rep_reported",
        "no_prior_controlled_rep_reported",
        "unsure",
    ]


class AssistedPullupCapabilityResponse(AssistedPullupCapabilityInput):
    """Only the owner's prior-experience self-report."""


class FoodPreferencesInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    diet: Literal["mixed", "vegetarian", "vegan"]
    allergy_status: Literal["unsure", "none_reported", "listed"]
    allergies: list[Annotated[str, Field(min_length=1, max_length=64)]] = Field(max_length=20)
    budget_level: Literal["economical", "standard", "flexible"]
    prep_minutes: int = Field(ge=0, le=180)
    meal_times: list[Annotated[str, Field(min_length=5, max_length=5)]] = Field(min_length=1, max_length=8)


class FoodPreferencesResponse(FoodPreferencesInput):
    """Six public preference fields, without owner IDs or persistence internals."""


class EnergyPreferencesInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    equation_sex: Literal["male", "female", "unsure"]
    activity_category: Literal["inactive", "low_active", "active", "very_active", "unsure"]
    context: Literal["general_adult", "pregnant", "breastfeeding", "clinical", "unsure"]


class EnergyPreferencesResponse(EnergyPreferencesInput):
    """Only the three selected choices; no owner, calorie target, or storage metadata."""


class AdultEnergyEstimateResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    energy_kcal_per_day: float = Field(gt=0, allow_inf_nan=False)
    method_version: Literal["dri-2023-adult-eer-v1"]
    equation_sex: Literal["male", "female"]
    activity_category: Literal["inactive", "low_active", "active", "very_active"]


class CaloriePreviewInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    adjustment_kcal: int = Field(ge=0, le=250)


class CaloriePreviewResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    maintenance_kcal_per_day: float = Field(gt=0, allow_inf_nan=False)
    adjustment_kcal_per_day: int = Field(ge=-250, le=250)
    preview_kcal_per_day: float = Field(ge=1500, allow_inf_nan=False)
    goal_direction: Literal["gain", "lose", "maintain"]
    energy_method_version: Literal["dri-2023-adult-eer-v1"]
    policy_version: Literal["manual-adjustment-preview-2026-11-04-v1"]
    status: Literal["preview"]


class CalorieProposalResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    proposal_id: UUID
    created_at: datetime
    status: Literal["pending", "approved"]
    maintenance_kcal_per_day: float = Field(gt=0, allow_inf_nan=False)
    adjustment_kcal_per_day: int = Field(ge=-250, le=250)
    preview_kcal_per_day: float = Field(ge=1500, allow_inf_nan=False)
    goal_direction: Literal["gain", "lose", "maintain"]
    energy_method_version: Literal["dri-2023-adult-eer-v1"]
    policy_version: Literal["manual-adjustment-preview-2026-11-04-v1"]


class CalorieProposalListResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    items: list[CalorieProposalResponse] = Field(max_length=20)
    next_before: UUID | None


class CalorieApprovalInput(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    confirm: bool = Field(strict=True)

    @field_validator("confirm")
    @classmethod
    def requires_explicit_true(cls, value: bool) -> bool:
        if value is not True:
            raise ValueError("Explicit confirmation is required.")
        return value


class CalorieTargetResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    target_id: UUID
    proposal_id: UUID
    version: int = Field(ge=1)
    status: Literal["active", "superseded"]
    target_kcal_per_day: float = Field(ge=1500, allow_inf_nan=False)
    approved_at: datetime


class CalorieTargetListResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)

    items: list[CalorieTargetResponse] = Field(max_length=20)
