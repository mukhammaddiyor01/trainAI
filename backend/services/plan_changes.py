"""Describe changes between two validated weekly plan drafts."""

from dataclasses import dataclass

from backend.services.plan_content import PlanContentReview, PlannedExercise, PlannedMeal
from backend.services.plan_snapshots import PlanContentSnapshot


@dataclass(frozen=True)
class ExerciseChange:
    exercise_id: str
    before: PlannedExercise | None
    after: PlannedExercise | None


@dataclass(frozen=True)
class MealChange:
    local_time: str
    before: PlannedMeal | None
    after: PlannedMeal | None


@dataclass(frozen=True)
class DayPlanChange:
    weekday: int
    exercises: tuple[ExerciseChange, ...]
    exercise_order_changed: bool
    meals: tuple[MealChange, ...]


def compare_plan_content(
    previous: PlanContentReview | PlanContentSnapshot, proposed: PlanContentReview | PlanContentSnapshot,
) -> tuple[DayPlanChange, ...]:
    """Compare normalized content reviews supplied by the server."""
    if type(previous) not in (PlanContentReview, PlanContentSnapshot) or type(proposed) not in (PlanContentReview, PlanContentSnapshot):
        raise ValueError("Provide two validated plan content reviews.")
    if (tuple(day.weekday for day in previous.days) != tuple(range(1, 8))
            or tuple(day.weekday for day in proposed.days) != tuple(range(1, 8))):
        raise ValueError("Provide complete Monday-based weekly reviews.")

    changes = []
    for old, new in zip(previous.days, proposed.days):
        old_exercises = {entry.exercise_id: entry for entry in old.exercises}
        new_exercises = {entry.exercise_id: entry for entry in new.exercises}
        exercises = tuple(
            ExerciseChange(key, old_exercises.get(key), new_exercises.get(key))
            for key in sorted(old_exercises.keys() | new_exercises.keys())
            if old_exercises.get(key) != new_exercises.get(key)
        )
        old_order = tuple(key for key in old_exercises if key in new_exercises)
        new_order = tuple(key for key in new_exercises if key in old_exercises)
        old_meals = {meal.local_time: meal for meal in old.meals}
        new_meals = {meal.local_time: meal for meal in new.meals}
        meals = tuple(
            MealChange(key, old_meals.get(key), new_meals.get(key))
            for key in sorted(old_meals.keys() | new_meals.keys())
            if old_meals.get(key) != new_meals.get(key)
        )
        if exercises or old_order != new_order or meals:
            changes.append(DayPlanChange(old.weekday, exercises, old_order != new_order, meals))
    return tuple(changes)


@dataclass(frozen=True)
class PlanChangeDetail:
    weekday: int
    kind: str
    item_id: str
    change_type: str
    before: str | None
    after: str | None


def _exercise_summary(exercise: PlannedExercise | None) -> str | None:
    if exercise is None:
        return None
    dose = f"{exercise.repetitions} reps" if exercise.repetitions is not None else f"{exercise.hold_seconds}s hold"
    return f"{exercise.sets} sets, {dose}, {exercise.rest_seconds}s rest"


def _meal_summary(meal: PlannedMeal | None) -> str | None:
    if meal is None:
        return None
    from math import fsum

    return f"{len(meal.portions)} portions, {fsum(p.grams for p in meal.portions):.2f} g total"


def describe_plan_changes(
    previous: PlanContentReview | PlanContentSnapshot, proposed: PlanContentReview | PlanContentSnapshot,
    changes: tuple[DayPlanChange, ...],
) -> tuple[PlanChangeDetail, ...]:
    """Summarize normalized changes for display alongside their explanation keys."""
    details = []
    for day in changes:
        for entry in day.exercises:
            kind = "added" if entry.before is None else "removed" if entry.after is None else "updated"
            details.append(PlanChangeDetail(day.weekday, "exercise", entry.exercise_id, kind,
                                            _exercise_summary(entry.before), _exercise_summary(entry.after)))
        if day.exercise_order_changed:
            old = previous.days[day.weekday - 1].exercises
            new = proposed.days[day.weekday - 1].exercises
            common = {entry.exercise_id for entry in old} & {entry.exercise_id for entry in new}
            old_order = ", ".join(entry.exercise_id for entry in old if entry.exercise_id in common)
            new_order = ", ".join(entry.exercise_id for entry in new if entry.exercise_id in common)
            details.append(PlanChangeDetail(day.weekday, "exercise_order", "", "updated",
                                            old_order[:150], new_order[:150]))
        for meal in day.meals:
            kind = "added" if meal.before is None else "removed" if meal.after is None else "updated"
            details.append(PlanChangeDetail(day.weekday, "meal", meal.local_time, kind,
                                            _meal_summary(meal.before), _meal_summary(meal.after)))
    return tuple(sorted(details, key=lambda detail: (detail.weekday, detail.kind, detail.item_id)))
