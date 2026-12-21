"""Summarize explicit sleep durations in the current local week."""

from dataclasses import dataclass
from datetime import date, timedelta

from backend.services.sleep_entries import SleepEntryDetails, validate_sleep_entry


@dataclass(frozen=True)
class SleepWeekSummary:
    week_start: date
    week_end: date
    through_date: date
    recorded_dates: int
    unrecorded_dates: int
    total_minutes: int | None
    average_minutes: float | None


def summarize_sleep_week(today: date, entries: tuple[SleepEntryDetails, ...]) -> SleepWeekSummary:
    """Average only recorded dates; zero minutes is an explicit observation."""
    if type(today) is not date or type(entries) is not tuple or len(entries) > 7:
        raise ValueError("Provide bounded local-week sleep observations.")
    monday = today - timedelta(days=today.weekday())
    dates = set()
    total = 0
    for entry in entries:
        if type(entry) is not SleepEntryDetails:
            raise ValueError("Provide valid sleep observations.")
        validated = validate_sleep_entry(entry.local_date, entry.sleep_minutes, today)
        if validated.local_date < monday or validated.local_date in dates:
            raise ValueError("Provide unique dates in the current local week.")
        dates.add(validated.local_date)
        total += validated.sleep_minutes
    return SleepWeekSummary(monday, monday + timedelta(days=6), today, len(dates),
                            (today - monday).days + 1 - len(dates),
                            total if dates else None, total / len(dates) if dates else None)
