# Weekly Meal Observations

The plain service summarizes explicitly recorded meals from Monday through the
owner-local current date. It reports the number of recorded dates and meals and
the sum of each known nutrient. Multiple meals on a date remain separate.

An empty week has unknown totals. If any meal lacks a nutrient, that nutrient's
total remains unknown. Recorded totals do not represent complete daily intake,
adherence, or a recommended target. Missing days are never filled with zero.

The input is bounded to 350 meals and rejects dates outside the current week.
The owner-scoped weekly read derives the local date from the saved profile and
reads Monday through today. It holds a profile read lock while loading meals and
portions, consistent with the write lock used by meal saves. More than 350 meals
fails explicitly instead of returning a partial total. The recent four-meal API
list is not used as weekly input.

`GET /api/meal-review` requires a session and saved profile, rejects query
parameters, and returns only the bounded summary. Missing profiles return 404;
weeks above the supported limit return 409. The private `/meal-review` page
shows the current week, recorded counts and known nutrient totals. Missing
values remain unknown. It links to the meal log and does not change plans.

When an approved calorie target exists, the review also reports its active
version and daily reference. Recorded energy is divided by the number of dates
with records, and the signed difference is recorded average minus current
reference. Unknown energy or no recorded dates gives no comparison. This uses
the current reference even for dates before approval; partial records cannot
establish adherence. The API returns `energy_comparison` as null without an
active target. The owner profile read lock protects the snapshot against meal
writes and target approvals. No target or log is changed.
