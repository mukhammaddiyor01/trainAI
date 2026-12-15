"""Plain validation for explicit workout-day difficulty and fatigue reports."""

from dataclasses import dataclass
from datetime import date


DIFFICULTY_CHOICES = ("easy", "moderate", "hard", "unsure")
FATIGUE_CHOICES = ("low", "moderate", "high", "unsure")


class InvalidWorkoutExperience(ValueError):
    """A report violates the supported date or choice contract."""


@dataclass(frozen=True)
class WorkoutExperienceDetails:
    local_date: date
    difficulty: str | None
    fatigue: str | None


def validate_workout_experience(
    local_date: date,
    difficulty: str | None,
    fatigue: str | None,
    today: date,
) -> WorkoutExperienceDetails:
    """Validate independent self-reports for one owner-local workout day."""
    if type(today) is not date or type(local_date) is not date or local_date > today:
        raise InvalidWorkoutExperience("Enter a valid local date that is not in the future.")
    if difficulty is None and fatigue is None:
        raise InvalidWorkoutExperience("Report difficulty, fatigue, or both.")
    if difficulty is not None and (type(difficulty) is not str or difficulty not in DIFFICULTY_CHOICES):
        raise InvalidWorkoutExperience("Choose a supported difficulty answer.")
    if fatigue is not None and (type(fatigue) is not str or fatigue not in FATIGUE_CHOICES):
        raise InvalidWorkoutExperience("Choose a supported fatigue answer.")
    return WorkoutExperienceDetails(local_date, difficulty, fatigue)
