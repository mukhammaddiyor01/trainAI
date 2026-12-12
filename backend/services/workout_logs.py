"""Plain validation for user-reported exercise sets; this module prescribes nothing."""

from dataclasses import dataclass
from datetime import date

from backend.services.catalogs import ExerciseDetails
from backend.services.exercise_prescriptions import REVIEWED_IDENTITIES, SOURCE_REVISION


MAX_WORKOUT_SETS = 20
MAX_REPETITIONS_PER_SET = 100
MAX_HOLD_SECONDS_PER_SET = 600


class InvalidWorkoutLog(ValueError):
    """A reported exercise entry is outside the supported input contract."""


@dataclass(frozen=True)
class WorkoutSetInput:
    repetitions: int | None
    hold_seconds: int | None


@dataclass(frozen=True)
class LoggedWorkoutSet:
    repetitions: int | None
    hold_seconds: int | None


@dataclass(frozen=True)
class WorkoutLogDetails:
    local_date: date
    exercise_id: str
    sets: tuple[LoggedWorkoutSet, ...]


def _recording_mode(exercise: ExerciseDetails) -> str:
    if type(exercise) is not ExerciseDetails:
        raise InvalidWorkoutLog("Choose an exercise from the reviewed catalog.")
    identity = REVIEWED_IDENTITIES.get(exercise.id)
    current_facts = (exercise.source_id, exercise.name, exercise.force,
                     exercise.primary_muscles, exercise.required_equipment)
    if (identity is None or current_facts != identity[:5]
            or exercise.source_revision != SOURCE_REVISION):
        raise InvalidWorkoutLog("Choose an exercise from the reviewed catalog.")
    return "hold" if exercise.force == "static" else "repetitions"


def validate_workout_log(
    local_date: date,
    exercise: ExerciseDetails,
    sets: list[WorkoutSetInput] | tuple[WorkoutSetInput, ...],
    today: date,
) -> WorkoutLogDetails:
    """Validate reported sets for one exact catalog exercise and owner-local day."""
    if type(local_date) is not date or type(today) is not date or local_date > today:
        raise InvalidWorkoutLog("Enter a valid local date that is not in the future.")
    mode = _recording_mode(exercise)
    if type(sets) not in (list, tuple) or not 1 <= len(sets) <= MAX_WORKOUT_SETS:
        raise InvalidWorkoutLog("Record from 1 to 20 completed sets.")

    logged_sets = []
    for entry in sets:
        if type(entry) is not WorkoutSetInput:
            raise InvalidWorkoutLog("Each set must contain supported workout data.")
        if mode == "hold":
            if (entry.repetitions is not None or type(entry.hold_seconds) is not int
                    or not 1 <= entry.hold_seconds <= MAX_HOLD_SECONDS_PER_SET):
                raise InvalidWorkoutLog("Enter a hold duration from 1 to 600 seconds for each set.")
            logged_sets.append(LoggedWorkoutSet(None, entry.hold_seconds))
        else:
            if (entry.hold_seconds is not None or type(entry.repetitions) is not int
                    or not 1 <= entry.repetitions <= MAX_REPETITIONS_PER_SET):
                raise InvalidWorkoutLog("Enter 1 to 100 completed repetitions for each set.")
            logged_sets.append(LoggedWorkoutSet(entry.repetitions, None))

    return WorkoutLogDetails(local_date, exercise.id, tuple(logged_sets))
