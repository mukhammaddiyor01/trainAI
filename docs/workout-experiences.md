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
The service returns an immutable value and performs no I/O. No storage, API,
or browser collection is implemented by this service. Future storage must
derive ownership and today's date on the server, and preserve the recorded
local date if the profile time zone changes.
