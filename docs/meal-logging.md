# Manual Meal Logging

The plain `validate_meal_log` service accepts an explicit owner-local date,
whole-minute local clock time, and 1–50 exact catalog food IDs with positive
gram amounts up to 10000 per portion. These are input limits, not recommended
portions. The caller supplies the current owner-local date; future dates fail.
Clock time is a local label without a time-zone offset or DST-fold identity.

The service uses the existing portion arithmetic and retains each food's
raw/cooked identity. Repeated portions are additive. Missing nutrients remain
unknown in the corresponding total. It does not infer unlogged meals, select
foods, establish allergy safety, or update calorie targets. Nutrient-only
catalog records remain blocked from automatic selection.

## Owner-scoped storage

Migration 0016 adds a UUID per meal and ordered portion rows. Creating a meal
always creates a distinct record, including at the same local minute. Correcting
a meal requires its ID and replaces its portions atomically after an owner check.
The saved profile supplies the time zone for date validation. Recent reads return
at most 30 meals. Nutrients are recomputed from the local catalog on read;
the stored data contains food IDs and grams, not nutrient snapshots.

The configured database was not migrated. No automatic food selection or allergy
assessment occurs.

## Protected API

`POST /api/meal-logs` creates a meal. `PUT /api/meal-logs/{id}` replaces an
owner's meal and portions. Both require exact Origin and strict JSON up to 8192
bytes with `local_date`, `local_time` (HH:MM), and `portions` (food_id and grams).
`GET /api/meal-logs` returns the four most recent full meals to keep response
size bounded. All routes require a session and reject query fields. Foreign and
missing IDs return the same 404.

## Private form

`/meal-log` requires a signed-in account and saved profile. Users choose exact
catalog foods and gram amounts, add portions, and correct one of the four recent
meals by ID. Local JavaScript uses POST for creation and PUT for corrections.
The form does not recommend foods or assess allergies. Two focused page tests
passed using disposable PostgreSQL; manual browser interaction was not verified.
