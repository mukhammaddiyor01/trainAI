# Weekly Review

The private review combines the dates with explicit weight, meal, workout set,
workout experience, and sleep records. It covers Monday through today in the
saved profile time zone. Each category counts a date once, even when several
meals or exercise sets were recorded. Experience reports remain independent
of workout sets. An unrecorded date is unknown.

With at least two weight dates, the review shows the difference between the
first and last recorded weights in the week. This observation cannot establish
a trend, body composition, or a reason to change a plan. A recorded meal date
does not establish complete intake, and a workout date does not establish
adherence to a plan.

`GET /api/weekly-evidence` requires the signed-in owner and a saved profile.
It rejects query parameters and returns only bounded date counts and the
optional weight difference. The read holds a shared profile lock while querying
each owner's dates. `/weekly-review` presents the summary and links to the
individual reviews. Neither endpoint writes records or changes targets.

The individual review pages contain the underlying observations. This summary
does not assess readiness or propose a plan revision. Plan versions and an
explicit approval workflow remain separate work.
