"""Create a deterministic fingerprint of validated weekly plan inputs."""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from uuid import UUID

from backend.services.assisted_pullup_capability import (
    AssistedPullupCapabilityDetails, validate_assisted_pullup_capability,
)
from backend.services.calorie_preview import preview_calorie_adjustment
from backend.services.catalog_use import exercise_selection_blockers, food_selection_blockers
from backend.services.catalogs import ExerciseDetails, FoodDetails, validate_exercise, validate_food
from backend.services.energy_preferences import EnergyPreferencesDetails, validate_energy_preferences
from backend.services.exercise_prescriptions import reviewed_exercise_dose
from backend.services.food_preferences import FoodPreferencesDetails, validate_food_preferences
from backend.services.goals import GoalDetails, validate_goal
from backend.services.movement_limitations import MovementLimitationsDetails, validate_movement_limitations
from backend.services.plank_capability import PlankCapabilityDetails, validate_plank_capability
from backend.services.profiles import ProfileDetails, validate_profile
from backend.services.training_preferences import TrainingPreferencesDetails, validate_training_preferences

PLAN_SOURCE_FORMAT = "weekly-plan-sources-v1"


@dataclass(frozen=True)
class TargetCalculationInputs:
    age: int
    height_cm: float
    weight_kg: float
    goal: GoalDetails
    energy: EnergyPreferencesDetails


@dataclass(frozen=True)
class PlanTargetReference:
    id: UUID
    owner_id: UUID
    version: int
    status: str
    adjustment_kcal: int
    kcal_per_day: float
    energy_method_version: str
    policy_version: str
    calculation_inputs: TargetCalculationInputs


@dataclass(frozen=True)
class PlanSourceSnapshot:
    format_version: str
    digest: str


def validated_plan_catalogs(
    exercises: tuple[ExerciseDetails, ...], foods: tuple[FoodDetails, ...],
) -> tuple[tuple[ExerciseDetails, ...], tuple[FoodDetails, ...]]:
    """Revalidate catalog values before using them in a plan or its fingerprint."""
    def catalog_rows(items, item_type):
        if type(items) is not tuple or not 1 <= len(items) <= 1000 or any(type(item) is not item_type for item in items):
            raise ValueError("Provide a bounded validated catalog.")
        if any(type(item.id) is not str for item in items) or len({item.id for item in items}) != len(items):
            raise ValueError("Catalog IDs must be unique.")
        if item_type is ExerciseDetails:
            items = tuple(validate_exercise(asdict(item)) for item in items)
        else:
            validated = []
            for item in items:
                record = asdict(item)
                nutrients = [{"id": key, "unit": unit, "amount": record.pop(field)} for key, unit, field in (
                    (1008, "kcal", "energy_kcal"), (1003, "g", "protein_g"),
                    (1004, "g", "fat_g"), (1005, "g", "carbohydrate_g"),
                )]
                record.update(basis_g=100, nutrients=nutrients)
                validated.append(validate_food(record))
            items = tuple(validated)
        return tuple(sorted(items, key=lambda item: item.id))

    return catalog_rows(exercises, ExerciseDetails), catalog_rows(foods, FoodDetails)


def plan_source_snapshot(
    owner_id: UUID, profile: ProfileDetails, goal: GoalDetails, training: TrainingPreferencesDetails,
    food: FoodPreferencesDetails, energy: EnergyPreferencesDetails, movement: MovementLimitationsDetails,
    target: PlanTargetReference, exercises: tuple[ExerciseDetails, ...], foods: tuple[FoodDetails, ...],
    plank: PlankCapabilityDetails | None = None, assisted_pullup: AssistedPullupCapabilityDetails | None = None,
) -> PlanSourceSnapshot:
    """Fingerprint server-loaded inputs and an active target for this owner."""
    if (type(owner_id) is not UUID or type(profile) is not ProfileDetails or type(goal) is not GoalDetails
            or type(training) is not TrainingPreferencesDetails or type(food) is not FoodPreferencesDetails
            or type(energy) is not EnergyPreferencesDetails or type(movement) is not MovementLimitationsDetails
            or type(target) is not PlanTargetReference):
        raise ValueError("Provide complete validated plan inputs.")
    profile = validate_profile(profile.age, profile.height_cm, profile.weight_kg, profile.timezone)
    goal = validate_goal(goal.direction, goal.starting_weight_kg, goal.target_weight_kg)
    training = validate_training_preferences(training.experience, training.activity, training.equipment,
                                           training.weekdays, training.session_minutes)
    food = validate_food_preferences(food.diet, food.allergy_status, food.allergies, food.budget_level,
                                     food.prep_minutes, food.meal_times)
    energy = validate_energy_preferences(energy.equation_sex, energy.activity_category, energy.context)
    movement = validate_movement_limitations(movement.status)
    if plank is not None:
        if type(plank) is not PlankCapabilityDetails:
            raise ValueError("Provide a valid plank report.")
        plank = validate_plank_capability(plank.answer)
    if assisted_pullup is not None:
        if type(assisted_pullup) is not AssistedPullupCapabilityDetails:
            raise ValueError("Provide a valid pull-up report.")
        assisted_pullup = validate_assisted_pullup_capability(assisted_pullup.answer)
    if (type(target.id) is not UUID or type(target.owner_id) is not UUID or target.owner_id != owner_id
            or target.status != "active" or type(target.version) is not int or target.version < 1
            or type(target.calculation_inputs) is not TargetCalculationInputs
            or type(target.kcal_per_day) not in (int, float) or not 0 < target.kcal_per_day < float("inf")):
        raise ValueError("Provide a valid active calorie target reference.")
    saved = target.calculation_inputs
    if type(saved.goal) is not GoalDetails or type(saved.energy) is not EnergyPreferencesDetails:
        raise ValueError("Provide the approved target's calculation inputs.")
    saved_profile = validate_profile(saved.age, saved.height_cm, saved.weight_kg, profile.timezone)
    saved_goal = validate_goal(saved.goal.direction, saved.goal.starting_weight_kg, saved.goal.target_weight_kg)
    saved_energy = validate_energy_preferences(saved.energy.equation_sex, saved.energy.activity_category, saved.energy.context)
    if ((saved_profile.age, saved_profile.height_cm, saved_profile.weight_kg) != (profile.age, profile.height_cm, profile.weight_kg)
            or saved_goal != goal or saved_energy != energy):
        raise ValueError("The active calorie target needs review against the current inputs.")
    preview = preview_calorie_adjustment(profile, energy, goal, target.adjustment_kcal)
    if (target.kcal_per_day != preview.preview_kcal_per_day
            or target.energy_method_version != preview.energy_method_version or target.policy_version != preview.policy_version):
        raise ValueError("The active calorie target needs review against the current inputs.")

    exercises, foods = validated_plan_catalogs(exercises, foods)
    exercise_reviews = []
    for exercise in exercises:
        dose = reviewed_exercise_dose(exercise)
        exercise_reviews.append({
            "id": exercise.id, "blockers": exercise_selection_blockers(exercises, exercise.id, training, movement, plank),
            "dose": None if dose is None else asdict(dose),
        })

    payload = {
        "format": PLAN_SOURCE_FORMAT, "owner": str(owner_id), "profile": asdict(profile), "goal": asdict(goal),
        "training": asdict(training), "food": asdict(food), "energy": asdict(energy), "movement": asdict(movement),
        "target": {**asdict(target), "id": str(target.id), "owner_id": str(target.owner_id),
                   "kcal_per_day": float(target.kcal_per_day), "calculation_inputs": {
                       "age": saved_profile.age, "height_cm": saved_profile.height_cm,
                       "weight_kg": saved_profile.weight_kg, "goal": asdict(saved_goal), "energy": asdict(saved_energy),
                   }},
        "plank": None if plank is None else asdict(plank),
        "assisted_pullup": None if assisted_pullup is None else asdict(assisted_pullup),
        "exercises": [asdict(item) for item in exercises], "foods": [asdict(item) for item in foods],
        "exercise_reviews": exercise_reviews,
        "food_reviews": [{"id": item.id, "blockers": food_selection_blockers(item, food)} for item in foods],
    }
    try:
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("utf-8")
    except (TypeError, ValueError):
        raise ValueError("Provide serializable validated plan inputs.") from None
    return PlanSourceSnapshot(PLAN_SOURCE_FORMAT, sha256(encoded).hexdigest())
