# Workout-Day Experience Reports

The plain service in `backend/services/workout_experiences.py` validates an
explicit report about a workout day. It is independent of exercise set logs.
For this first contract, a report covers the user's overall experience for one
local calendar date. Separate sessions on the same date are not represented.
The report can be recorded without a set log and does not prove a workout occurred.

## Choices

- Difficulty is the user's overall perception of the workout day: `easy`,
  `moderate`, `hard`, or `unsure`.
- Fatigue is the user's perceived tiredness after the workout day: `low`,
  `moderate`, `high`, or `unsure`.
- Either answer may be omitted, but at least one must be supplied. An omitted
  answer is unknown and remains distinct from an explicit `unsure` answer.

These are application labels for self-report, without clinical thresholds or
inferred scores. They do not establish safety, readiness, recovery, technique,
or a reason to change a plan. Do not derive either answer from repetitions,
sleep, exercise identity, or missing logs.

The caller supplies an explicit local date and the current date in the saved
profile's time zone. Future dates and invalid or coerced choices are rejected.
The service returns an immutable value and performs no I/O.

## Owner-scoped storage

Migration 0015 adds one row per owner and local date, with a cascading profile
foreign key, exact choice checks, and a requirement for at least one answer.
There is no default or backfill. Saving the same date replaces the complete
report atomically, including any omitted answer. The storage layer locks the
owner's profile and derives today from its saved time zone before revalidating.
Previously recorded dates stay unchanged after a time-zone edit. Recent reads
are owner-scoped and limited to 30 dates, newest first.

The configured database was not migrated. No workout log, profile, calorie
target, or plan is changed by a report.

## Protected API

`GET /api/workout-experiences` returns up to 30 newest owner reports.
`PUT /api/workout-experiences` accepts `local_date` and optional `difficulty`
and `fatigue` fields. At least one answer is required. A save replaces the
whole report for that date, so an omitted answer becomes null. Responses contain
only those three fields. Both routes reject query parameters. Writes require
the exact Origin and at most 2048 JSON bytes. The session supplies ownership;
the saved profile supplies the time zone.

## Private browser form

`/workout-experiences` requires sign-in and a saved profile. The form starts
with no selected answers and allows editing a recent report. Saving replaces
both answers for the selected date. Local JavaScript sends a bounded PUT,
prevents duplicate submissions, and reloads the saved history. No report is
stored in browser storage. The page does not assess readiness or change plans.
