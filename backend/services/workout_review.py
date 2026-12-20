"""Summarize explicit workout observations for the current local week."""

from dataclasses import dataclass
from datetime import date, timedelta

from backend.services.exercise_prescriptions import REVIEWED_IDENTITIES
from backend.services.workout_experiences import (
    DIFFICULTY_CHOICES, FATIGUE_CHOICES, WorkoutExperienceDetails, validate_workout_experience,
)
from backend.services.workout_logs import (
    MAX_HOLD_SECONDS_PER_SET, MAX_REPETITIONS_PER_SET, MAX_WORKOUT_SETS,
    LoggedWorkoutSet, WorkoutLogDetails,
)


@dataclass(frozen=True)
class ExerciseWeekObservation:
    exercise_id: str
    recorded_dates: int
    completed_sets: int
    repetitions: int | None
    hold_seconds: int | None


@dataclass(frozen=True)
class WorkoutWeekSummary:
    week_start: date
    week_end: date
    workout_dates: int
    exercise_records: int
    completed_sets: int
    exercises: tuple[ExerciseWeekObservation, ...]
    experience_dates: int
    difficulty_counts: tuple[tuple[str, int], ...]
    fatigue_counts: tuple[tuple[str, int], ...]
    omitted_difficulty: int
    omitted_fatigue: int


def summarize_workout_week(
    today: date, logs: tuple[WorkoutLogDetails, ...], experiences: tuple[WorkoutExperienceDetails, ...],
) -> WorkoutWeekSummary:
    """Count reported values without inferring missed sessions or plan adherence."""
    if (type(today) is not date or type(logs) is not tuple or type(experiences) is not tuple
            or len(logs) > 7 * len(REVIEWED_IDENTITIES) or len(experiences) > 7):
        raise ValueError("Provide bounded weekly workout observations.")
    start = today - timedelta(days=today.weekday())
    keys: set[tuple[date, str]] = set()
    grouped: dict[str, list[WorkoutLogDetails]] = {}
    for log in logs:
        if (type(log) is not WorkoutLogDetails or type(log.local_date) is not date
                or not start <= log.local_date <= today or type(log.exercise_id) is not str
                or log.exercise_id not in REVIEWED_IDENTITIES or type(log.sets) is not tuple
                or not 1 <= len(log.sets) <= MAX_WORKOUT_SETS):
            raise ValueError("Provide valid workout records from the current local week.")
        key = (log.local_date, log.exercise_id)
        if key in keys:
            raise ValueError("Provide unique date and exercise records.")
        is_hold = REVIEWED_IDENTITIES[log.exercise_id][2] == "static"
        for entry in log.sets:
            if type(entry) is not LoggedWorkoutSet:
                raise ValueError("Provide valid reported sets.")
            value = entry.hold_seconds if is_hold else entry.repetitions
            other = entry.repetitions if is_hold else entry.hold_seconds
            maximum = MAX_HOLD_SECONDS_PER_SET if is_hold else MAX_REPETITIONS_PER_SET
            if other is not None or type(value) is not int or not 1 <= value <= maximum:
                raise ValueError("Provide valid reported sets.")
        keys.add(key)
        grouped.setdefault(log.exercise_id, []).append(log)

    observations = []
    for exercise_id, records in sorted(grouped.items()):
        sets = [entry for record in records for entry in record.sets]
        is_hold = REVIEWED_IDENTITIES[exercise_id][2] == "static"
        observations.append(ExerciseWeekObservation(
            exercise_id, len(records), len(sets),
            None if is_hold else sum(entry.repetitions for entry in sets),
            sum(entry.hold_seconds for entry in sets) if is_hold else None,
        ))

    reported_dates: set[date] = set()
    difficulty = dict.fromkeys(DIFFICULTY_CHOICES, 0)
    fatigue = dict.fromkeys(FATIGUE_CHOICES, 0)
    omitted_difficulty = omitted_fatigue = 0
    for report in experiences:
        if (type(report) is not WorkoutExperienceDetails or type(report.local_date) is not date
                or not start <= report.local_date <= today or report.local_date in reported_dates):
            raise ValueError("Provide unique workout reports from the current local week.")
        validate_workout_experience(report.local_date, report.difficulty, report.fatigue, today)
        reported_dates.add(report.local_date)
        if report.difficulty is None:
            omitted_difficulty += 1
        else:
            difficulty[report.difficulty] += 1
        if report.fatigue is None:
            omitted_fatigue += 1
        else:
            fatigue[report.fatigue] += 1

    return WorkoutWeekSummary(
        start, start + timedelta(days=6), len({day for day, _ in keys}), len(keys),
        sum(item.completed_sets for item in observations), tuple(observations), len(reported_dates),
        tuple(difficulty.items()), tuple(fatigue.items()), omitted_difficulty, omitted_fatigue,
    )
