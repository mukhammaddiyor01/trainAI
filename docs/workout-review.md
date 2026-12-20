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

The service has no database or HTTP dependency. A later owner-scoped read must
load the complete local week rather than the recent 20 logs or 30 reports.
