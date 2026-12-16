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

This increment provides validation only. Storage must derive the owner and
today from the authenticated profile, preserve the reported portions, and define
explicit correction and same-minute collision behavior before exposing writes.
