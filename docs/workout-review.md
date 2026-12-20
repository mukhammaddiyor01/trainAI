# Weekly Workout Observations

The plain service summarizes explicit records from Monday through the caller's
current owner-local date. It accepts at most one log per date and catalog exercise
and one experience report per date. Duplicate, future, out-of-week, unknown ID,
and invalid set or answer inputs are rejected.

For each exercise it reports recorded dates, completed sets, and either repetitions
or hold seconds. These units stay separate. Exercise records and workout dates
are counted separately because several exercises may occur on one date.

Experience reports are counted independently from exercise logs. Difficulty and
fatigue counts retain `unsure` as an explicit answer and count omitted answers
separately. A report without a set log does not establish a workout, and a day
without a report remains unknown. These observations cannot establish adherence,
readiness, technique, or a reason to revise a plan.

The service has no database or HTTP dependency.

## Owner-scoped weekly read

`read_workout_review` derives today from the saved profile time zone and holds
a profile read lock while loading sets and experience reports from Monday through
today. Both write paths lock the same profile. The read covers the complete
week and bounds rows by seven dates, the catalog size, and 20 sets per exercise.
It fails on excess rows or incomplete set numbering. A missing profile returns
no summary. The read does not modify stored records.

## Protected API

`GET /api/workout-review` requires a signed-in session and a saved profile.
It rejects query parameters and returns the bounded summary with per-exercise
units and explicit difficulty and fatigue counts. Missing profiles return 404,
excess rows return 409, and invalid stored observations return a generic 503.
The owner comes from the session. Existing response size, rate, and private
response controls apply. The endpoint performs no writes.

## Private review page

`/workout-review` requires a signed-in account and saved profile. It displays
the current local week's recorded dates, sets, exercise units and independent
experience reports. Empty weeks and omitted answers remain explicit. Excess
rows produce a 409 without partial totals, and invalid or unavailable storage
produces a generic 503. Links lead to the existing logging pages.
