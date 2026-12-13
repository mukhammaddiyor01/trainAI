# Manual Workout Logging Boundary

This increment starts the daily exercise-log stage without generating or
recommending workouts. A log records only what the user reports completing; it
does not prove technique, fitness, safety, or exercise-plan adherence.

## Plain service contract

`backend/services/workout_logs.py` accepts one explicit owner-local calendar
date, one exact exercise from the pinned reviewed catalog, and 1–20 reported
sets. Dynamic exercises record 1–100 repetitions per set. The static Plank
record stores 1–600 hold seconds per set. These are bounded input limits, not
prescribed volumes or targets. The service rejects future dates and mismatched
set fields, and returns immutable plain Python values.

The source ID, revision, and exercise facts must match the reviewed catalog
identity registry. A movement's readiness blockers do not prevent a user from
recording that they performed it; logging does not clear those blockers. The
service does not infer `missed` from an absent date and does not calculate load,
calories, fatigue, difficulty, technique quality, or a personal recommendation.

## Owner-scoped persistence

Migration 0014 stores each set under the authenticated profile owner, local date,
exact reviewed exercise ID, and set number. PostgreSQL enforces owner foreign-key
cascade, set-number and value bounds, and one row per set. For this MVP, saving
the same exercise again on the same local date explicitly replaces that day's
set list in one transaction; separate same-exercise sessions on one date are
not represented. The storage layer rechecks the pinned catalog identity and
derives today from the saved profile's IANA time zone before writing. Recent
reads are owner-filtered and capped at 20 date/exercise records.

No migration is applied to the configured database in this increment. The
strict API and private browser form remain separate increments.

## Scope still to implement

The strict guarded API and private browser form remain to implement. Do not
connect the log to an unapproved plan, change profile weight or calorie targets,
or use it to claim exercise suitability. Later daily review must distinguish
reported completions from missing logs.
