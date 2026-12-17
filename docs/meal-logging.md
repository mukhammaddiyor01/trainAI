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

The configured database was not migrated. A guarded API and private form remain
separate increments. No automatic food selection or allergy assessment occurs.
