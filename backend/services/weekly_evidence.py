"""Describe the coverage of explicit observations in one local week."""

from dataclasses import dataclass
from datetime import date, timedelta

from backend.services.weight_entries import WeightEntryDetails, validate_weight_entry


@dataclass(frozen=True)
class DateCoverage:
    recorded_dates: int
    unrecorded_dates: int


@dataclass(frozen=True)
class WeeklyEvidence:
    week_start: date
    through_date: date
    elapsed_dates: int
    weight: DateCoverage
    meal: DateCoverage
    workout: DateCoverage
    experience: DateCoverage
    sleep: DateCoverage
    observed_weight_change_kg: float | None


def summarize_weekly_evidence(
    today: date, weights: tuple[WeightEntryDetails, ...], meal_dates: tuple[date, ...],
    workout_dates: tuple[date, ...], experience_dates: tuple[date, ...], sleep_dates: tuple[date, ...],
) -> WeeklyEvidence:
    """Count distinct recorded dates per category without inferring adherence."""
    if type(today) is not date or type(weights) is not tuple or len(weights) > 7:
        raise ValueError("Provide bounded local-week observations.")
    monday = today - timedelta(days=today.weekday())
    elapsed = (today - monday).days + 1
    validated_weights = []
    for entry in weights:
        if type(entry) is not WeightEntryDetails:
            raise ValueError("Provide valid weight observations.")
        validated_weights.append(validate_weight_entry(entry.local_date, entry.weight_kg, today))

    def coverage(days: tuple[date, ...]) -> DateCoverage:
        if (type(days) is not tuple or len(days) > 7
                or any(type(day) is not date or not monday <= day <= today for day in days)
                or len(set(days)) != len(days)):
            raise ValueError("Provide unique dates in the current local week.")
        return DateCoverage(len(days), elapsed - len(days))

    weight = coverage(tuple(entry.local_date for entry in validated_weights))
    ordered = sorted(validated_weights, key=lambda entry: entry.local_date)
    change = ordered[-1].weight_kg - ordered[0].weight_kg if len(ordered) >= 2 else None
    return WeeklyEvidence(monday, today, elapsed, weight, coverage(meal_dates), coverage(workout_dates),
                          coverage(experience_dates), coverage(sleep_dates), change)
