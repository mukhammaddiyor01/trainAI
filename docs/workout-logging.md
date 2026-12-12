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

## Scope still to implement

This is the validation layer only. Owner-scoped PostgreSQL storage, a migration,
strict guarded API, date derivation from the owner's saved IANA time zone, and a
private browser form are separate increments. Do not connect the log to an
unapproved plan, change profile weight or calorie targets, or use it to claim
exercise suitability. Later daily review must distinguish reported completions
from missing logs.
