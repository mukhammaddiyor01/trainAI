# TrainAI — Completed Tasks and Session Handoff

## Current Checkpoint — Revision Change Summaries

- Added before and after summaries for exercise, order and meal changes.
  The editor shows them beside the explanation fields.
- The API returns up to 50 summaries and indicates truncation.
  All explanation keys remain available.
- The full disposable PostgreSQL suite passed 355 tests, including
  changed and unchanged draft responses. JavaScript syntax passed.
- Browser interaction was not manually verified. The configured database
  was not accessed.
- Next: review the remaining catalog and nutrition policy evidence.

## Current Checkpoint — Revision Explanations

- The draft editor collects explanations for the change keys returned by
  review and can save a pending proposal after readiness passes.
- The proposal API accepts an expected base version and checks it inside
  the transaction. Approval remains separate.
- All 355 disposable PostgreSQL tests passed, including stale base checks.
  JavaScript syntax passed before a final input control adjustment.
- The configured database was not accessed. Browser interaction was not
  manually verified. Existing catalog and policy blockers remain active.
- Next: review the remaining catalog and nutrition policy evidence.

## Current Checkpoint — Weekly Revision Preview

- Added comparison of a draft against the owner's active plan, including
  the change keys that require explanations.
- The editor can load the active version and display the required keys.
- The full disposable PostgreSQL suite passed 354 tests. JavaScript syntax
  passed. Revision preview tests simulate readiness only when creating the
  initial version. The configured database was not accessed.
- Browser interaction was not manually verified. Proposal creation remains
  subject to catalog and policy blockers.
- Next: connect explicit revision explanations to the editor when proposal
  readiness permits saving.

## Current Checkpoint — Weekly Food Quantities

- Exposed grouped food quantities in the draft review API and editor.
  Preparation states remain separate.
- Reviewed the code diff. Automated tests and browser interaction were not
  run for this increment.
- Next: review catalog composition and nutrition policy evidence. Existing
  proposal blockers remain active.

## Session Handoff — Resume Next Session

- Weekly draft review, manual editor, session capacity comparison, weekly
  energy comparison and macronutrient coverage are implemented and pushed
  to `develop`. The latest full disposable PostgreSQL run passed 353 tests.
- The configured database was not accessed. Browser interaction for the
  latest editor changes has not been manually verified.
- Resume by reading all project-owned Markdown and checking the current
  branch and handoff. Review catalog composition and nutrition-policy
  evidence before enabling proposals. Existing blockers remain active.

## Current Checkpoint — Weekly Macronutrient Coverage

- Added independent weekly protein, fat and carbohydrate totals with
  known-day counts. Missing values keep the respective total unknown.
- Draft review exposes the totals through the API and editor.
- All 353 disposable PostgreSQL tests passed. JavaScript syntax passed.
  The temporary cluster was removed. The configured database was not accessed.
- No nutrient adequacy thresholds or approval rules were added. Existing
  catalog and policy blockers remain.
- Next: review catalog composition and nutrition-policy evidence.

## Current Checkpoint — Weekly Energy Comparison

- Added a validated seven-day energy comparison that preserves unknown days
  and distinguishes net difference from mean absolute daily difference.
- The draft API and editor display the weekly comparison.
- All 351 disposable PostgreSQL tests passed, including cancellation,
  missing values and invalid inputs. JavaScript syntax passed.
- The configured database was not accessed. No nutrition tolerance or
  automatic approval policy was introduced.
- Next: review the remaining catalog and nutrition policy evidence.

## Current Checkpoint — Session Capacity Comparison

- Added deterministic comparisons of known hold and rest time against each
  training day's available seconds. Untimed repetitions remain unresolved.
- Draft review exposes the comparison in its API and editor. Exhausted
  capacity with untimed repetitions adds a readiness issue.
- Boundary and API checks passed in the full 348-test disposable PostgreSQL
  suite. JavaScript syntax passed. The temporary cluster was removed.
  The configured database was not accessed; browser interaction was not
  manually verified.
- Next: review the remaining duration and nutrition policies and catalog
  evidence. Automatic proposal creation remains blocked.

## Current Checkpoint — Manual Weekly Draft Editor

- Added the private weekly draft editor with seven weekday sections,
  bounded exercise and meal entries, and catalog selections.
- The editor calls the nonpersistent draft review API and shows issue counts
  and daily energy differences. Editing clears stale results.
- All 347 tests passed in disposable PostgreSQL. JavaScript syntax passed.
  The temporary cluster was removed. The configured database was not accessed.
- Browser interaction was not manually verified. Drafts are not saved and
  current catalog and policy blockers still prevent proposal creation.
- Next: review the outstanding catalog and policy evidence before enabling
  proposal generation.

## Current Checkpoint — Nonpersistent Weekly Draft Review

- Added a guarded draft-review endpoint that evaluates explicit days against
  current saved inputs without creating a proposal or changing a version.
- The response reports issue counts and daily energy differences, preserving
  unknown values. Existing readiness blockers remain active.
- Tests cover authentication, Origin, strict input, missing inputs, duplicate
  weekdays, real readiness blockers and absence of saved versions.
- All 346 tests passed in disposable PostgreSQL. The cluster was removed.
  The configured database was not accessed or migrated.
- Next: connect an explicit draft-entry interface to this review endpoint.
  Proposal creation remains blocked until catalog and policy review is complete.

## Current Checkpoint — Private Weekly Plan Review Pages

- Added signed-in weekly plan history and owner-scoped proposal and version
  detail pages. The review displays each saved day, exercise doses, meal
  portions and revision explanations.
- Added explicit confirmation before calling the guarded approval API.
  Successful approval opens the resulting version. Stale requests require
  a new review.
- Added page tests for anonymous access, owner isolation and approval.
  All 344 tests passed against a disposable PostgreSQL cluster, which was
  removed afterward. Successful proposals use simulated readiness in tests.
- The configured database was not accessed or migrated. Browser interaction
  was not manually tested. Current catalog blockers still prevent live
  proposal creation.
- Next: build a bounded draft-entry workflow once the reviewed catalog and
  readiness requirements permit real proposals.

## Current Checkpoint — Private Weekly Plan API

- Added guarded proposal creation, proposal reads, explicit approval, and
  version history and day reads under /api/weekly-plans.
- Strict schemas bound drafts, explanations and responses. Writes require
  the exact Origin. Ownership comes from the session.
- The full disposable PostgreSQL suite passed 342 tests, including API
  isolation, input limits and approval retries. Success checks simulate a
  future passing readiness policy. Current catalog blockers remain active.
- The temporary cluster was removed. The configured database was not accessed
  or migrated. No browser interface was added.
- Next: add a private plan view for the existing version and proposal reads.

## Current Checkpoint — Weekly Plan Transactions

- Added owner scoped proposal creation and approval transactions. The profile
  lock also coordinates training, food, energy, movement and capability writes.
- Approval rechecks current inputs, content and revision explanations. It
  preserves version history and returns the original version on retry.
- The full disposable PostgreSQL suite passed 339 tests, including migration
  round trips and transaction checks. Transaction success tests simulate a
  future passing readiness policy. Current catalog blockers remain active.
- The temporary cluster was removed. The configured database was not accessed
  or migrated. No HTTP endpoint was added.
- Next: expose guarded plan reads and proposal actions when the product flow
  can supply a reviewed draft.

## Current Checkpoint — Weekly Plan Storage Schema

- Added models and migration 0017 for weekly proposals and version snapshots.
  Composite foreign keys bind references to the same owner. Unique constraints
  protect version numbers, proposal approvals and the single active version.
- The schema stores content and revision explanations. Initial proposals have
  no base version or explanation.
- Migration execution and automated verification were not performed. The
  configured database was not accessed.
- Next: implement the transaction that reloads current inputs, validates
  readiness and explanations, and activates a version atomically.

## Current Checkpoint — Revision Approval Decision

- Connected revision explanations and current readiness to the version approval
  decision. Checks owner, base version, source and content digests, and reasons.
- Approved retries return the original version. Live approval remains blocked
  by the existing catalog and readiness policies.
- Twelve focused checks and all 336 disposable PostgreSQL tests passed. The temporary cluster was removed.
- The decision service does not persist or activate a plan.
- Next: implement transactional storage for proposals, explanations, and
  versions with ownership and concurrent approval checks.

## Current Checkpoint — Revision Explanations

- Added a plain service binding explicit explanations to each changed exercise,
  exercise order, and meal in a pending revision.
- Checks the base owner and version, content digests, and exact reason coverage.
  The fingerprint includes the proposal, source, and explanations.
- Eleven focused checks and all 335 disposable PostgreSQL tests passed. The temporary cluster was removed.
- The rationale is supplied explicitly and is not independently verified.
- Next: connect the explanation to the persistence and approval workflow once
  the existing readiness and catalog constraints are resolved.

## Current Checkpoint — Plan Revision Comparison

- Added comparison of normalized weekly drafts by weekday, including exercise
  changes, relative exercise order, and meals at each local time.
- The comparison reports before and after values for review. It does not
  establish suitability or activate a plan.
- Ten focused checks and all 334 disposable PostgreSQL tests passed. The temporary cluster was removed.
- Next: connect reviewed change reasons to the proposal workflow when the
  remaining catalog and readiness policies are resolved.

## Current Checkpoint — Weekly Shopping List

- Added weekly shopping totals from validated draft portions, grouped by exact
  food ID and preparation state. Raw and cooked quantities remain separate.
- Content and readiness reviews return the list alongside existing blockers.
  No package sizes or cooking yields are assumed.
- Next: continue catalog evidence review and resolve the remaining plan
  readiness policies before enabling proposals.

## Current Checkpoint — Weekly Energy Comparison

- Added weekly planned energy, target difference, and mean absolute daily
  difference to the readiness review. Unknown days leave weekly planned
  comparisons unknown. Signed daily differences remain available.
- The existing daily target is an estimate. No acceptance threshold was
  established by the reference, so the nutrition policy blocker remains.
- Automated tests were not run for this increment. No database or API changed.
- Next: resolve catalog evidence and the remaining timing and nutrition policies
  before enabling plan proposals.

## Current Checkpoint — Session Timing Bounds

- Added per-workout-day timing results to content and readiness reviews.
  Known seconds include static holds and between-set rest. Dynamic repetitions
  remain untimed, and the remaining seconds do not establish full duration.
- Seven focused checks and all 331 disposable PostgreSQL tests passed.
  The temporary cluster was removed. No configured database was accessed.
- No proposal, API, or plan is stored. Next: review nutrition target alignment
  and the outstanding catalog evidence before enabling plan proposals.

## Current Checkpoint — Plan Readiness Review

- Added a readiness service that checks the source snapshot and draft together,
  returns both digests, and compares daily energy totals to the active target.
- Selection issues and unknown nutrients remain explicit. The review reports
  missing policies for full session duration and energy target alignment.
- Five focused checks and the full disposable PostgreSQL suite passed with
  329 tests. The temporary cluster was removed. No configured database was used.
- No proposal or plan version is stored. Next: review the outstanding timing
  and target alignment policies alongside the existing catalog evidence.

## Current Checkpoint — Weekly Plan Content Review

- Added a plain service to review seven-day drafts, available strength days,
  meal times, catalog IDs, portion bounds, and exercise dose candidates.
- The review returns a normalized content digest, daily nutrient totals, and
  selection blockers. Current catalog entries remain blocked from selection.
- Source and content checks passed in the full disposable PostgreSQL run
  with 327 tests. The temporary cluster was removed. No configured database
  was accessed.
- Session duration beyond the known minimum and nutrition target alignment
  still need reviewed policies. No plan can be approved through this service.
- Next: define and implement the remaining plan readiness checks before
  storing proposals and versions.

## Current Checkpoint — Weekly Plan Source Snapshot

- Added plain Python validation and a deterministic source digest for weekly
  plan proposals. It covers owner identity, validated profile and preferences,
  target reference, catalog records, and selection review results.
- The active calorie target must match the current calculation inputs and
  preview policy. Catalog order does not affect the digest.
- Automated tests were not added or run for this increment. The service has no
  storage or API. See `docs/plan-versions.md` for the snapshot contract.
- Next: implement validation of explicit weekly plan content using reviewed
  exercise doses, recovery, food composition, and schedule constraints.

## Current Checkpoint — Plan Version Approval Rules

- Added a plain Python approval decision service for weekly plan proposals.
  It requires confirmation, rejects changed source snapshots and base versions,
  and returns the original version on an approved retry.
- Added unit coverage for initial and replacement versions, stale inputs,
  ownership mismatches, inconsistent state, and retries after supersession.
- Five focused checks and the full disposable PostgreSQL suite passed with
  324 tests. The temporary cluster was removed.
- The plan content validator, persistence transaction, API, and UI remain to be
  implemented. The service makes no database changes. See `docs/plan-versions.md`.
- Next: define the validated weekly plan content and source snapshot contract
  using the existing exercise and food review gates.

## Current Checkpoint — Combined Weekly Review

- Added `/weekly-review` and guarded `/api/weekly-evidence` for owner-scoped
  coverage of weight, meals, workout sets, experience reports, and sleep.
- Counts distinct dates through today and shows a weight difference only with
  two or more measurements. Missing dates remain unknown. The review makes no
  plan changes.
- The full disposable PostgreSQL suite passed 319 tests. New checks cover
  date boundaries, duplicates, empty observations, owner isolation, multiple
  records on one date, and page rendering. The temporary cluster was removed.
  Manual browser verification was not performed. No configured database was used.
- Next: define the plan version and approval boundary before implementing
  proposals for changes to an actual weekly plan.

## Current Checkpoint — Weekly Sleep Review

- Added a current local week sleep summary, owner-scoped read, guarded API,
  and private page linked from the account view.
- The summary counts elapsed dates and averages explicit durations only.
  Missing dates and zero-minute entries remain distinct.
- Automated tests and browser verification were not run for this increment.
  No configured database was accessed or migrated.
- Next: define a combined weekly evidence summary using the existing observations
  before proposing any plan changes.

## Current Checkpoint — Private Weekly Workout Review — 2026-12-20

- Added the authenticated, profile-first `/workout-review` page and account
  navigation. It shows recorded sets, exercise units and independent experience
  reports with explicit empty, omitted and unavailable states.
- Three focused page checks and the full disposable PostgreSQL suite passed
  with 315 tests. The temporary cluster was removed. Authenticated browser
  rendering was not manually verified. No configured database was accessed.
- Next: review the documented product scope for the next bounded feature and
  keep observations separate from any future plan changes.

## Current Checkpoint — Weekly Workout API — 2026-12-20

- Added read-only `/api/workout-review` with session ownership, query rejection,
  bounded response schemas, and explicit missing-profile and storage error states.
- Three focused API checks and the full disposable PostgreSQL suite passed with
  312 tests. Checks cover isolation, empty weeks, response fields, and redacted
  errors. The temporary cluster was removed. No configured database was accessed.
- Next: add the private profile-first weekly workout review page using the API
  summary and existing visual patterns.

## Current Checkpoint — Weekly Workout Storage — 2026-12-20

- Added an owner-scoped read for the complete current local week of workout
  sets and experience reports. It uses the profile time zone and a shared
  profile lock, and rejects incomplete set numbering and excessive rows.
- Four focused checks and the full disposable PostgreSQL suite passed with
  309 tests. Checks cover separate units, missing answers, local week boundaries,
  owner isolation, and weeks exceeding the recent log limit. The temporary
  cluster was removed. No configured database was accessed or migrated.
- Next: add a guarded read-only API with an explicit response schema, then a
  private view in a separate increment.

## Current Checkpoint — Weekly Workout Observations — 2026-12-20

- Added a plain service for current-week workout sets and explicit difficulty
  and fatigue reports. It keeps repetitions and hold seconds separate, rejects
  duplicate or out-of-week records, and preserves omitted versus unsure answers.
- Workout dates and experience dates remain independent. Missing dates are
  unknown; no adherence or plan revision is inferred. See `docs/workout-review.md`.
- No automated tests were added or run in this increment. No database, API,
  migration, or UI changed. Next: implement an owner-scoped complete-week read
  using the saved profile time zone and a profile read lock, then add a guarded
  API and private view in separate increments.

## Current Checkpoint — Recorded Energy Reference — 2026-12-19

- Added a read-only comparison to the weekly meal review using the owner's
  active approved calorie target version. It reports recorded energy per
  recorded date and the signed difference from the current daily reference.
- Missing targets or unknown energy remain explicit. The reference may cover
  dates before approval and does not establish complete intake or adherence.
- Full disposable PostgreSQL regression passed 305 tests; the cluster was
  removed. The preceding meal creation → correction → weekly review browser
  flow was verified with synthetic data. The new comparison was verified by
  API and rendered-page tests, with two-owner isolation.
- No configured database was accessed or migrated. Next: define a bounded
  weekly review of workout observations and experience reports, preserving
  missing dates and keeping plan changes separate.

## Current Checkpoint — Private Weekly Meal Review

- Added profile-first `/meal-review` with recorded counts, nutrient totals,
  unknown and empty states, and explicit overflow handling.
- Added account navigation and a link to meal logging. Two focused page tests
  passed in disposable PostgreSQL. Manual browser interaction was not verified.
- No configured database was accessed or migrated. Next: verify the complete
  flow and continue the weekly review workflow within project scope.

## Current Checkpoint — Guarded Meal Review API

- Added read-only `/api/meal-review` with session-derived ownership, strict
  response fields, query rejection, and explicit missing-profile/limit errors.
- Two focused tests passed in disposable PostgreSQL, including owner isolation.
- Next: add the private profile-first weekly summary view. No configured
  database was migrated or accessed.

## Current Checkpoint — Weekly Meal Review Storage — 2026-12-19

- Added owner-scoped current-week reading using the profile time zone and a
  profile read lock. All recorded meals are included up to the 350-meal bound;
  overflow fails explicitly. No recent-list truncation is used.
- Three focused PostgreSQL tests passed, including six meals for one owner and
  isolation from another owner. The temporary cluster was removed.
- Next: add a guarded read-only API for the summary, then a private view.

## Current Checkpoint — Weekly Meal Summary Service — 2026-12-18

- Added a pure current-week meal summary with recorded-date and meal counts,
  bounded input, and independent unknown nutrient propagation. Missing days
  remain unknown. No targets or plans are changed.
- Two focused tests passed. No database, API or UI changed.
- Next: implement an owner-scoped bounded weekly read using the saved profile
  time zone. Do not use the four-meal recent list as a weekly data source.

## Current Checkpoint — Private Meal Form — 2026-12-18

- Added profile-first `/meal-log`, account navigation, and local JavaScript
  for explicit portion entry, creation and correction by meal ID.
- The page shows the four recent meals and preserves their complete portions
  when editing. It uses the guarded API and makes no food recommendations.
- Two focused page tests passed in disposable PostgreSQL. Manual browser
  interaction and the full suite were not run. The configured database was not
  migrated. Next: verify the complete browser flow and regression suite.

## Current Checkpoint — Guarded Meal-Log API

- Added authenticated meal creation, owner-scoped correction and recent reads.
  Writes require exact Origin and strict bounded JSON. Full responses are limited
  to four recent meals to respect the shared response budget.
- Two focused tests passed in disposable PostgreSQL, covering validation,
  ownership and correction. The configured database was not migrated.
- Next: add a private profile-first form using the existing API and local assets.

## Current Checkpoint — Meal-Log Storage — 2026-12-17

- Added migration 0016 and owner-scoped storage with ordered portions. Each new
  meal gets a UUID, allowing separate meals at the same local minute. Corrections
  require the owner and meal ID and atomically replace portions.
- Recent reads are limited to 30 meals. Nutrients are recomputed from the local
  catalog. Two focused PostgreSQL tests and migration round trips passed.
- Regenerated the ER diagram for 18 tables. The configured database was not
  migrated. No API or form was added.
- Next: add guarded strict GET/PUT API with bounded input and owner-derived
  identity, then the private form in a separate increment.

## Current Checkpoint — Manual Meal-Log Validation — 2026-12-16

- Added a plain meal-log service for explicit local dates, whole-minute times,
  and exact catalog portions. It preserves preparation identity and unknown
  nutrients through the existing portion calculator. It selects no foods.
- Three focused service tests passed. No database, API, or UI was changed in
  this increment. The preceding full-suite attempt was interrupted.
- Next: define correction and same-minute collision semantics, then implement
  owner-scoped PostgreSQL storage in a separate verified increment. Keep food
  selection and allergy safety independent of manual reporting.

## Current Checkpoint — Private Workout Experience Form — 2026-12-16

- Added the profile-first `/workout-experiences` page with explicit difficulty
  and fatigue choices, recent report editing, and guarded API saves.
- Added local assets and account navigation. The form replaces the complete
  date report and keeps omitted answers distinct from unsure.
- Reports remain independent of exercise logs and readiness. Migration 0015
  has not been applied to the configured database.
- Both focused page tests passed in disposable PostgreSQL. The full-suite run
  stalled at an existing concurrent goal test and was interrupted. Browser
  interaction was not verified. Next, complete full regression and continue
  the daily logging workflow with the next documented product increment.

## End-of-Day Handoff — 2026-12-15 (Asia/Seoul)

- Completed workout-day experience validation (`3051a7b`), owner-scoped
  PostgreSQL storage and migration 0015 (`261802a`), and guarded API
  (`ee96dfb`). The API supports explicit difficulty and fatigue reports with
  bounded owner-only reads and complete date corrections.
- All 286 checks passed in disposable PostgreSQL, including migration round
  trips. Temporary clusters were removed. The configured database was not
  accessed or migrated. No private browser form has been added yet.
- Resume on `develop` after reading AGENTS.md, this handoff, README.md, and all
  current project-owned Markdown files. Check Git status and preserve any changes.
- Next concrete task is the private workout-experience form. Require sign-in
  and a saved profile, show explicit choices without default answers, and allow
  correction from the bounded recent history. Use the existing guarded API and
  local assets. Keep reports independent of set logs and readiness.
- Migration 0015 remains an explicit operator step for the configured database.
  Do not apply it implicitly. No automatic continuation was scheduled.

## Current Checkpoint — Guarded Workout-Day Experience API — 2026-12-15

- Added strict GET/PUT `/api/workout-experiences` with session-derived ownership,
  exact-Origin writes, a 2048-byte body cap, and allowlisted responses.
- PUT replaces the complete date report; omitted answers remain null. GET returns
  at most 30 owner reports. Both reject query fields. Profile-local date checks
  remain in storage, and missing profiles return 409 on writes.
- Added API checks for anonymous and cross-origin access, two-owner isolation,
  profile-first behavior, strict/duplicate/oversized JSON, query spoofing, and
  invalid-update preservation. The first focused run exposed a test expecting
  200 for logout instead of its documented 204; the assertion was corrected.
- All 286 tests passed in disposable PostgreSQL, including migration round
  trips and cleanup. No configured database was accessed or migrated. No browser
  check was run because this increment has no UI.
- Next: add the private profile-first browser form with explicit choices and
  correction of recent reports. Keep reports independent of workout readiness.

## Current Checkpoint — Workout-Day Experience Storage — 2026-12-15

- Added migration 0015, PostgreSQL constraints, and owner-scoped atomic report
  replacement with profile-local date validation. Recent reads are capped at 30.
- The profile is locked during saves. Missing answers remain distinct from
  `unsure`, and changing the profile zone does not rewrite stored dates.
- Four focused tests passed against disposable PostgreSQL, including owner
  isolation, concurrent complete updates, constraints/cascade, and model parity.
  The full 283-test suite and migration round trip also passed. Temporary
  clusters were removed. The configured database was not accessed.
- Regenerated the dark ER diagram for all 16 tables at revision 0015, including
  the previously omitted workout-log sets. No API or browser form was added.
- Next: add guarded strict GET/PUT API in a separate increment, with server-derived
  ownership, exact Origin for writes, bounded JSON and allowlisted responses.
  Follow with the private form. Do not migrate the configured database implicitly.

## Current Checkpoint — Workout-Day Experience Validation — 2026-12-15

- Added a plain Python service for explicit workout-day difficulty and fatigue
  reports. Each answer is optional independently, with at least one required.
  Missing answers remain distinct from `unsure`; dates must be explicit and no
  later than the caller-supplied owner-local today.
- The contract covers one overall workout-day report per local date and does
  not infer experience from sets, sleep, or readiness. Separate sessions on the
  same date are not represented. No storage, API, UI, or database changed.
- All four focused service tests passed, covering valid combinations, partial
  reports, immutability, strict choices, and date boundaries. See
  docs/workout-experiences.md. No database or browser checks were run.
- Next: add constrained owner-scoped PostgreSQL storage and an additive migration
  in a separate increment. Derive today from the saved profile time zone and
  preserve missing versus unsure. Follow with guarded API and private UI.

Last updated: 2026-12-15 (Asia/Seoul).
The last implementation continuation read all 25 existing project-owned Markdown files
before changing application code.

## Current Checkpoint — Private Workout-Log Form

- Added authenticated/profile-first `/workout-log` page. The form uses reviewed
  catalog IDs and switches between repetition and hold-second fields. Users can
  add/remove up to 20 sets, save explicit owner-local dates, and load a recent
  record into the form to correct it. The server-rendered history is capped at
  20 owner-scoped records.
- Kept the interface explicit that values are user-reported and that missing
  days do not indicate missed workouts. Added account navigation, local CSS/JS,
  and updated README/workout-log docs.
- Focused API, storage, schema-parity, and page checks passed in an isolated
  PostgreSQL cluster. The first pass found and fixed detached ORM reads and a
  route/storage DTO mismatch; the final focused run passed all 10 tests,
  including migration/model parity. The runner also completed downgrade/upgrade
  and removed its temporary cluster.
- Synthetic browser flow registered and signed into a disposable account, saved
  a UTC profile, added two Squat repetition sets, loaded and corrected that
  record, then saved a Plank hold. The page showed updated private history; no
  console warnings/errors appeared. The disposable server and database were
  stopped and removed. The configured database was not accessed or migrated.
- Next: continue the daily logging stage with a separate plain-Python service
  for explicit workout-session difficulty and fatigue self-reports. Keep those
  observations separate from rep counts and do not infer safety or readiness.

## Completed Checkpoint — Guarded Workout-Log API

- Added strict PUT/GET `/api/workout-logs` schemas and routes. Writes require
  the session-derived owner and exact Origin, reject query fields, and enforce
  the 2048-byte parser limit plus bounded date, catalog ID, and set payloads.
  Reads return at most 20 complete owner-scoped records through an allowlisted
  response schema.
- Wired safe validation/profile-required errors into the existing handler and
  registered the route. Updated workout-log, security, and README boundaries.
- No tests were run. No migration was applied and no configured database was
  accessed. Migration 0014 is required before the storage can be used.
  Syntax compilation and `git diff --check` passed.
- The private form is tracked in the newer checkpoint above.

## Current Checkpoint — Owner-Scoped Workout-Log Persistence

- Added PostgreSQL model and additive migration 0014 for per-set user-reported
  workout logs. Database constraints bound exercise IDs, set numbers, reps, and
  hold seconds; profile deletion cascades to that owner's logs.
- Added owner-scoped save/correction and bounded recent-read persistence. The
  save operation locks the owner's profile, derives today's date from its IANA
  time zone, revalidates against the pinned exercise catalog, and atomically
  replaces the set list for one owner/date/exercise. Re-recording the same
  exercise on the same date is defined as correction; separate sessions for
  that exercise/date are not represented.
- Updated `docs/workout-logging.md`. No HTTP endpoint, browser form, configured
  database access, or migration application was performed. Tests were not run.
- Next: add strict guarded API schemas and routes for save/read, with bounded
  request/response sizes and the established authentication and same-Origin
  pipeline. Keep the owner server-derived and do not connect logs to plans or
  selector readiness.

## Current Checkpoint — Manual Workout-Log Validation

- Resumed from clean, synchronized `develop` at `ea043bc` and reviewed the
  project rules, current handoff, owner-local date logging patterns, catalog
  identities, and exercise-readiness boundaries.
- Added `backend/services/workout_logs.py`, a plain immutable validation service
  for one exact reviewed exercise on one explicit local date. It accepts 1–20
  reported sets, 1–100 repetitions per dynamic set, or 1–600 seconds per static
  Plank hold. These are input bounds, not exercise recommendations.
- Kept user-reported logging independent from automatic-selection readiness:
  logging a performed exercise does not prove suitability, clear blockers,
  create a planned workout, or infer a missed session from absent data.
- Added `docs/workout-logging.md`. No persistence, migration, endpoint, UI,
  calorie/load calculation, configured database, or user data changed. Tests
  were not run in this service-only increment.
- Next: implement owner-scoped persistence for these immutable log values, using
  the saved profile's IANA time zone to reject future owner-local dates; then add
  a strict guarded API and private form in separate increments. Keep workout
  plans and selector readiness separate. Do not apply migration 0013 to the
  configured database without a separate explicit request.
- Credential note: current local flows still need no third-party API key; OAuth
  and AI-provider credentials remain deferred until a specific integration is
  selected and reviewed.

## Current Checkpoint — Assisted Pull-up Prior-Experience Flow

- Feature and verification increments are committed and pushed to `origin/develop`:
  `8fa085d` and `3c8eaea`. The checkout was clean and synchronized at
  `3c8eaea` when this handoff was updated.
- Resumed from clean, synchronized `develop` at `0a9940e` after reviewing the
  project handoff and Markdown inventory. Screened exact records in pinned Free
  Exercise DB revision
  `f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5`.
- Added `exercise-assisted-pullups` as the seventh metadata candidate with its
  exact pinned source record, Unlicense provenance, literal null force value,
  and reviewed `pull_up_bar` plus `resistance_bands` requirements. Added its
  exact identity to the prescription-gap registry with suitability, dose,
  rest/recovery, and alternative gates still unresolved. The selector remains
  fail-closed; this does not generate or recommend a workout.
- Updated the existing catalog-count assertions and current catalog/readiness
  documentation. No database, migration, user data, or UI changed. Tests were
  not run in this increment.
- Reviewed NASM's exact band-assisted pull-up entry, the current ACSM resistance
  training position stand, and NHS general strength guidance. Recorded why their
  labels and broad ranges do not set TrainAI's assistance, rest, or recovery rule,
  and what prior-experience self-report can and cannot establish.
- Updated `docs/exercise-readiness.md`. No selector, exercise data, schema, or
  user records changed. No tests were run; this was a documentation-only source
  review.
- Defined the private capability-report question, three strict answer values,
  storage/API/privacy constraints, and the rule that it cannot clear selector
  blockers. No physical test or medical-clearance claim is involved.
- Implemented strict plain validation, one-row-per-profile PostgreSQL storage,
  and migration 0013 without defaults or backfill. The configured database was
  not accessed or migrated.
- Added strict owner-scoped GET/PUT `/api/assisted-pullup-capability` with the
  shared authenticated-account and exact-Origin guards, 2048-byte JSON bound,
  profile-first write, and answer-only response. Added the private
  `/assisted-pullup-capability` page with no default selection and prior-use-only
  wording, plus a link from workout readiness.
- Kept this self-report independent from `exercise_prescription_gaps` and every
  selector blocker. It does not test capability, choose band resistance, or
  establish suitability or medical clearance.
- Updated README, security, database, exercise-readiness, and ER-diagram
  documentation. Python AST parsing, JavaScript syntax, Alembic history, SVG
  generation, and `git diff --check` passed.
- Added focused regressions for anonymous and cross-origin guards, profile-first
  access, all three answers, two-owner isolation, strict/duplicate/oversized
  input, query spoofing, invalid-update preservation, saved page copy, and logout.
  All 3 focused tests passed in a disposable PostgreSQL cluster.
- The first full-suite run exposed one stale catalog-count assertion expecting
  six records. Updated it to seven; the next full disposable PostgreSQL run passed
  all 265 tests, including model/migration parity and migration downgrade/upgrade.
  The temporary cluster was removed; the configured database was not accessed.
- Next: continue the exact-ID evidence gate for the blocked assisted pull-up
  while leaving it unavailable to automatic selection. Do not apply migration
  0013 to the configured database without a separate explicit request.
- Credential note: this milestone uses local validation and PostgreSQL only;
  it does not need a third-party API key. Keep OAuth and AI-provider credentials
  deferred until a specific integration is selected and separately reviewed.

## Current Checkpoint — Pull-up Evidence Review

- Resumed from clean, synchronized `develop` after checking the Markdown
  inventory, current handoff, exact source record, and readiness rule. Compared
  the retained `Pullups` instructions with ACE pull-up classification, ACE's
  band-assisted chin-up progression, and NHS/ACSM population guidance.
- The pinned source labels this pull-up beginner while ACE labels it intermediate;
  neither establishes a user's ability. The assisted chin-up uses another grip
  and has no ID in the six-record catalog. General recommendations do not set
  pull-up assistance, an exact dose, rest/recovery, or individual suitability.
- Recorded the findings in `docs/exercise-readiness.md`; kept
  `exercise-pullups` blocked. All six retained exercise IDs now have an explicit
  source-review entry, but none is eligible for automatic selection. No catalog,
  application code, schema, or configured database changed. Tests/browser checks
  were not run for this documentation-only increment.
- Next: inspect the pinned Free Exercise DB revision for distinct, reusable
  alternative records that could be added with exact IDs and equipment mapping;
  keep dosage and suitability as separate gates.

## Current Checkpoint — One-arm Dumbbell Row Evidence Review

- Resumed from clean, synchronized `develop` after reading the project Markdown
  inventory and handoff. Compared the pinned `One-Arm_Dumbbell_Row` technique
  with ACE's bench-supported Single-arm Row and current general NHS/ACSM strength
  guidance.
- ACE's support setup is close but differs from the retained record and carries
  an intermediate label versus the catalog's beginner label; neither proves
  personal suitability. General repetition ranges do not establish an exact
  dose, a safe dumbbell load, or rest/recovery for this movement. Seated-row
  variants need different equipment and have no exact ID in the pinned catalog.
- Recorded the findings in `docs/exercise-readiness.md`; kept
  `exercise-one-arm-dumbbell-row` blocked. No catalog, application code, schema,
  or configured database changed. Tests/browser checks were not run for this
  documentation-only increment.
- Next: review the final remaining exact catalog movement,
  `exercise-pullups`, for a source-matched alternative and prescription.

## Current Checkpoint — Dumbbell Bench Press Evidence Review

- Resumed from clean, synchronized `develop` after reviewing the Markdown
  handoff and exact catalog evidence rules. Compared the pinned
  `Dumbbell_Bench_Press` record with the ACE flat-bench Chest Press technique,
  NHS population-level strength guidance, and the ACSM 2026 resistance-training
  summary.
- ACE technique is close to the catalog movement but is labeled intermediate
  while the catalog says beginner; neither label establishes individual
  suitability. The sources do not set a safe starting dumbbell load for this
  record. No exact-ID alternative with verified reuse terms was established.
- Recorded the limitations in `docs/exercise-readiness.md`; kept
  `exercise-dumbbell-bench-press` blocked. No catalog, application code, schema,
  or configured database changed. Tests/browser checks were not run for this
  documentation-only increment.
- Next: review one other exact catalog exercise for a source-matched alternative
  and prescription, preserving the per-ID evidence and fail-closed gates.

## Current Checkpoint — Push-up Evidence Review

- Resumed from clean, synchronized `develop` after reviewing the Markdown
  handoff and exact catalog review rules. Compared the `exercise-pushups` record
  with NHS wall press-up guidance, ACE floor push-up technique, an ACE
  professional knee-push-up progression, and population-level NHS/ACSM guidance.
- Wall and knee push-ups are distinct supported variants. ACE's full push-up
  technique uses shoulder-width hands rather than the retained record's roughly
  36-inch spacing. The possible alternatives lack a retained catalog ID with
  verified reuse terms; general guidance does not settle suitability and
  recovery for the exact catalog movement.
- Recorded the review in `docs/exercise-readiness.md`; kept
  `exercise-pushups` blocked. No catalog, application code, schema, or configured
  database changed. Automated tests/browser checks were not run for this
  documentation-only increment.
- Next: review one other exact catalog exercise for a source-matched alternative
  and prescription, preserving the per-ID evidence and fail-closed gates.

## Current Checkpoint — Bodyweight Squat Evidence Review

- Resumed from clean, synchronized `develop` after reading the project Markdown
  handoff and exercise-readiness rules. Reviewed NHS chair-supported mini-squat
  and sit-to-stand guidance against the exact retained `Bodyweight_Squat` ID,
  and checked the ACSM 2026 general resistance-training summary.
- The NHS examples use support or a chair and do not match the catalog's
  unsupported squat. Their five repetitions cannot be transferred; the source
  gives no between-set rest. ACSM's population guidance does not complete the
  movement-specific dose, recovery, suitability, and exact alternative review.
- Recorded the source mapping and kept `exercise-bodyweight-squat` blocked in
  `docs/exercise-readiness.md`. No catalog, code, schema, or configured database
  data changed. Automated tests and browser checks were not run; this was a
  documentation-only source review.
- Next: review one other exact catalog exercise for a source-matched alternative
  and prescription, preserving the per-ID evidence and fail-closed gates.

## Current Checkpoint — Plank Capability Flow Verification

- Reviewed the current project guidance and handoff before resuming. Migration
  0012 successfully upgraded and downgraded in the disposable PostgreSQL runner;
  model metadata matched the migrated schema. The configured database was not
  accessed and remains at its previously documented revision 0011.
- Added `tests/test_plank_capability_flow.py` to cover anonymous/origin guards,
  profile-first behavior, all four strict answers, owner isolation, query/body
  spoofing, duplicate and oversized JSON, invalid-input preservation, logout,
  and the saved browser-page state.
- The targeted flow passed all 3 tests. The complete disposable PostgreSQL suite
  passed all 262 tests, none skipped, including migration downgrade/upgrade and
  cleanup of the temporary cluster. No browser session or real user data was used.
- The follow-up source review found no source satisfying exact technique,
  per-record reuse evidence, and general-fitness dose/suitability together.
  Recorded the limits in docs/exercise-readiness.md; no catalog record, dose,
  or license was inferred. `alternative_unreviewed` remains active.
- Also reviewed RepDB's free-tier license and exact plank record. Its commercial
  in-app grant does not permit dataset/repository redistribution, and the record
  is forearm-and-toes with knees used only to exit the hold.
- The Army P3T source has a knee-based modified plank and progression, but is
  specifically for an at-home maternity-leave/postpartum program; its dosage is
  outside TrainAI's general-adult scope. Recorded this exclusion in
  docs/exercise-readiness.md.
- No inspected source currently clears the exact technique, reuse, and general
  suitability gates. Keep `alternative_unreviewed` active; next, review one
  other exact catalog exercise for a sourced alternative and prescription.

## Current Checkpoint — Knee-supported Plank Source Review

- Resumed from clean, synchronized `develop` after reading all 25 project-owned
  Markdown files. ACE confirms the forearm-and-knee plank is a distinct easier
  variant. NHS exercise leaflets describe different hold limits and repeat counts;
  one source is explicitly rehabilitation guidance. Recorded why those values
  cannot set one general TrainAI dose in docs/exercise-readiness.md.
- No retained Free Exercise DB record maps to the knee-supported variant. Kept
  `alternative_unreviewed` active instead of reusing the toe-plank ID or creating
  an unsupported catalog record. No source/catalog, code, schema, or user data
  changed. Automated and browser checks were not run; no disposable migration flow
  was exercised in this documentation-only increment.
- Next: verify migration 0012 and the private owner-isolated API/page flow in a
  disposable PostgreSQL environment. After that, choose an exact knee-supported
  source with compatible reuse rights before considering its catalog ID or dose.

## Current Checkpoint — Private Plank Capability Form

- Continued from clean, synchronized `develop` after reading all 25 project-owned
  Markdown files and the required frontend-design skill. Added the authenticated,
  profile-first `/plank-capability` page with four explicit answers, saved-state
  reload, bounded PUT submission, visible request status, and a link from workout
  readiness.
- The form describes a user's self-report only. It does not infer observed form,
  medical clearance, or create a workout. Existing API owns the answer and validates
  its strict four-value contract. Migration 0012 must be applied before this page
  can read or write the new table; the configured database was not accessed.
- README.md now documents the page, migration requirement, and navigation path.
  The commits are pushed to synchronized `develop` after preserving the remote
  README update (4d37d03).
- No automated tests or browser checks were run in this continuation. No model,
  dependency, or schema changes beyond previously committed migration 0012.
- Next: verify migration 0012 and full owner-isolated browser/API flow in a
  disposable PostgreSQL database; only then consider reviewing and adding a
  separate exact-ID knee-supported plank catalog variant.

## Current Checkpoint — Private Plank Capability API

- Continued from clean, synchronized `develop` after reading all 25 project-owned
  Markdown files. Added migration 0012 and a one-answer-per-profile table with
  a four-choice SQL constraint and cascading ownership (4ebc815). No default,
  backfill, or configured-database migration was applied.
- Added strict owner-scoped GET/PUT `/api/plank-capability` endpoints (8278f05).
  PUT requires same-origin, a 2048-byte bounded JSON body with exactly one
  allowlisted answer, and a saved profile. Responses contain only the answer.
  The self-report is not medical clearance or a movement assessment.
- The private form is still pending, so users cannot yet submit this answer in
  the browser. The offline selector remains fail-closed and still requires the
  prescription review and exact-ID alternative. Automated tests were not run in
  this continuation. No configured user data was read or changed.
- Next: add the private accessible form and owner-scoped saved state, then verify
  the migration round trip, anonymous/profile-first access, two-user isolation,
  strict body/origin limits, response allowlisting, and selector behavior.

## Current Checkpoint — Plank Capability Gate and Alternative Review

- Continued from clean, synchronized `develop` after reading all 25 project-owned
  Markdown files. Reviewed ACE's easier forearm-and-knee support against the
  existing forearm-and-toe plank. It remains a separate candidate variant with
  no exact local catalog ID, so it cannot yet fulfill the plan alternative rule.
  Recorded this and the four-answer capability boundary (5ae64d8).
- Added a plain validated 15-second capability self-report and a distinct
  front-plank selection blocker (b8ccf39). Missing, unable, pain/discomfort,
  and unsure answers stay distinct. A positive answer only clears this input;
  the prescription review remains blocked. No answer is inferred from training
  preferences or the general movement-limitation self-report.
- Ten focused tests and all 259 disposable PostgreSQL tests passed. No migration,
  API, UI, configured user row, dependency, or workout plan changed.
- Next: define and add an exact-ID knee-supported plank alternative with
  independently reviewed provenance, then collect the capability answer through
  an owner-scoped, bounded API and private form. Keep the prescription gate closed
  until suitability and alternative rules are fully reviewed.

## Current Checkpoint — Source-Matched Front Plank Dose Candidate

- Continued from clean, synchronized `develop` after reading all 25 project-owned
  Markdown files. ACE's Front Plank library matches the retained forearm-and-toe
  support variant; its linked Kick Start program supplies a 15–20-second hold,
  two sets, and 30 seconds between holds. An ACE core workout supplies
  non-consecutive recovery days. The exact evidence and limitation are recorded
  in docs/exercise-readiness.md (896e9d7).
- A plain source-matched dose candidate now records two 15-second holds, 30-second
  rest, and non-consecutive recovery (326c711). Changed catalog identity cannot
  inherit it. It is not a personalized prescription. Suitability and an exact-ID
  alternative remain unreviewed, so every exercise still fails the automatic
  selection gate.
- Eight focused tests and all 257 disposable PostgreSQL tests passed. No schema,
  API, UI, configured database record, dependency, or plan changed.
- Next: review an exact-ID lower-intensity plank alternative and determine what
  explicit capability/limitation input is needed before the plank can enter a
  deterministic plan. Do not use `none_reported` as proof of capability.

## Current Checkpoint — Exact-Source Exercise Prescription Gaps

- Continued from clean, synchronized `develop` after reading all 25 project-owned
  Markdown files. Compared the six pinned exercise variants with retained source
  records and current ACSM, NHS, and ACE guidance. Documented variant mismatches
  and missing suitability, dose, rest/recovery, and alternative evidence in a
  focused commit (0a9e546). No general guideline dose was transferred to a
  different catalog movement.
- Added a plain exact-ID review-gap service and kept automatic selection blocked
  for every exercise (6d8b619). Source ID, pinned revision, and equipment changes
  fail closed. Existing API/page blocker wording remains stable. No prescription,
  workout, database, or user record was created.
- All 256 disposable PostgreSQL tests passed, including two new exact-source
  tests. Dependency and offline catalog checks passed. The configured database
  remains at 0011; no migration or dependency changed.
- Next: find an exact supported exercise variant with evidence for individual
  applicability, bounded dose, rest/recovery, and an alternative; author and test
  its explicit rules before allowing that ID into a deterministic workout plan.
  Food composition evidence remains a separate meal-plan blocker.

## Current Checkpoint — Private Daily Sleep Duration Log

- Continued from clean, synchronized `develop` after reading all 24 project-owned
  Markdown files. Defined a non-diagnostic owner-local sleep duration boundary
  (77990e5), plain validation (1d9d792), constrained migration 0011 (e9dfda0),
  owner-scoped storage (6ef5061), guarded API (280ae69), and responsive private
  page (c2c3bd2) in separate focused commits.
- One explicit date stores 0–1440 whole minutes, with correction by date and a
  bounded newest-30 list. Zero is a recorded value; a missing day is unknown.
  No sleep quality, fatigue, adherence, or plan change is inferred.
- All 254 disposable PostgreSQL tests passed, including migration round trips,
  owner isolation, origin/input bounds, and page states. `pip check` and offline
  catalog verification passed. The ER diagram was updated to 12 tables and
  revision 0011 (d1169f3), then parsed and counted.
- Configured database was confirmed at 0010 without `sleep_entries`, then
  additively upgraded to 0011. Revision and new columns were checked using
  schema metadata only; no real user rows or secrets were read.
- Next: add explicit fatigue/difficulty observations or other daily logs, then
  broaden the weekly review without treating missing data as zero. Exercise
  prescription and food composition review remain plan-generation blockers.

## Current Checkpoint — Five-Week Weight Observation Review

- Continued from clean, synchronized `develop` after reading all 23 existing
  project-owned Markdown files. Recorded the read-only review boundary
  (92502f0), plain Monday-week summaries (4800b2a), owner-scoped five-week
  database read (cb397ae), guarded allowlisted GET API (ad1a07f), and private
  responsive page (a8073a2) in small verified commits.
- The current week and four prior weeks show recorded-date counts. Two dated
  observations permit only their observed difference; one or zero observations
  show no change. Missing dates remain unknown. No profile, goal, calorie
  target, or plan is revised. Read bounds cover up to 35 dates so the earlier
  30-entry log limit cannot truncate the fifth week.
- Focused service, storage, API, and page tests passed. All 242 disposable
  PostgreSQL checks passed with migration round trips and cleanup. `pip check`
  and offline catalog checks passed. The ER diagram was corrected to revision
  0010 and 11 tables (aec6f1e), with XML/table-count checks.
- No schema migration, configured user-record read, dependency, or automatic
  recommendation was introduced in this continuation. Next: define a broader
  weekly review only as additional explicit daily logs become available;
  preserve unknowns and require user approval for any later plan revision.

## Current Checkpoint — Private Daily Weight Logging

- Continued from clean synchronized `develop` after reading every existing
  project-owned Markdown file. Defined explicit owner-local date and kg rules
  (5d3b219), added plain validation (300d366), PostgreSQL table/migration 0010
  (2f80aa2), owner-scoped storage (6ff70ef), guarded bounded API (4c317c6),
  and responsive private page (e11eba3) as separate verified increments.
- A saved observation can be corrected by date; the 30 newest dates are shown.
  It never updates the profile, goal, proposal, or target. Anonymous access,
  profile-first flow, two-user isolation, forged ownership, malformed and
  oversized requests, date-zone boundaries, database constraints, and page
  rendering were checked. All 233 disposable PostgreSQL tests passed with
  migration round trips. `pip check` and offline catalog checks passed.
- Configured database was confirmed at 0009 with no conflicting table, then
  upgraded additively to 0010. Revision and new table columns were verified
  through schema metadata only. No real user rows or secrets were read.
- Next: build a bounded owner-scoped weekly weight review from explicit entries,
  keeping missing days unknown and distinguishing observations from advice.
  Exercise prescription and food composition reviews still block automatic plans.

## Current Checkpoint — Calorie Approval Browser Verification and UTC Fix

- Resumed from clean synchronized `develop` after reading all 22 project-owned
  Markdown files. A disposable synthetic browser flow completed registration,
  profile, gain goal, energy inputs, explicit preview, pending save, approval,
  and active version history. Approval produced version 1 and no meal/workout plan.
- The flow exposed a timestamp-label bug: a proposal creation time displayed
  nine hours apart from approval time while both private pages appended `UTC`.
  The mapping had passed through PostgreSQL's zone-aware value unchanged. Proposal
  values now normalize to UTC at the persistence-to-plain boundary (9ab15c5).
  Focused storage/page tests cover an explicit +09:00 value and the rendered
  UTC label. All 220 disposable PostgreSQL tests passed with migration round
  trips and owned-cluster cleanup; `pip check` and offline catalogs passed.
- Reviewed current ACSM, NHS, and CDC sources for exercise prescriptions. The
  NHS chair-supported mini-squat differs from the existing bodyweight squat
  catalog ID; no dose or suitability was transferred. The exact-source decision
  is recorded in docs/exercise-readiness.md (24dcb8d). All six exercises remain
  blocked from automatic selection.
- No schema, dependency, configured user record, active real target, workout,
  or meal plan changed. Next: author exact-ID exercise-specific evidence and
  application rules without treating self-report as clinical clearance.

## Current Checkpoint — Visible Strength-Day Options

- Continued from clean synchronized `develop` after reading all 22 project-owned
  Markdown files and the frontend-design guidance. The existing recovery-spaced
  pair service now feeds an expandable list on the private workout readiness
  page (25cff42). Names are derived from the signed-in owner's saved Monday-first
  availability; no pair is chosen, persisted, or treated as a workout.
- Page checks cover one valid pair, adjacent days with no pair, and cross-owner
  query spoofing. The full disposable PostgreSQL suite passed 219 tests, none
  skipped, with migration round trips and cluster cleanup. A synthetic browser
  session verified the expanded list and truthful empty movement answer. The
  temporary tab, server, account, and database were removed. `pip check` and
  offline catalog verification passed.
- No schema, dependency, real user record, exercise prescription, or plan changed.
  Next: review exercise-specific suitability and dosage evidence before opening
  selection; the availability options remain informational.

## Current Checkpoint — PostgreSQL ER Diagram

- Generated a dark, standalone SVG from the current SQLAlchemy metadata at
  schema revision 0009. It shows all 10 tables, PostgreSQL column types, PK/FK
  fields, nullability, and the current foreign-key relationships. The generator
  fails when model tables change without an updated layout.
- Checked SVG parsing, table count, PostgreSQL type labels, and browser rendering.
  Added the diagram and regeneration command to README. This documentation
  increment changes no schema, data, API, or workout behavior.

## Current Checkpoint — Private Workout Readiness View

- Continued after reading all 22 project-owned Markdown files and checking clean,
  synchronized `develop`. Added a single owner-scoped read of saved training and
  movement answers, with profile-first handling (22d5d37).
- Added authenticated `/workout-readiness` and an account link (909a466). The
  English page shows missing/saved inputs, optional recovery-spaced day-pair
  count, and equipment status for six catalog movements. Every movement still
  says prescription review pending; it selects no exercise or schedule and
  creates no workout. Responses use the existing private-page protections.
- Focused storage/page checks passed, including two-user isolation, anonymous
  redirect, profile-first access, and forged query-owner isolation. A synthetic
  disposable browser session verified profile-first onboarding and the empty
  readiness view. All 219 disposable PostgreSQL checks passed, none skipped,
  with migration round trips and owned-cluster cleanup. `pip check` and offline
  catalog verification passed. No schema, dependency, configured database, or
  real user record changed.
- Next: author and review exercise-specific suitability and prescription data
  before enabling selection. Keep self-reported limitations distinct from
  medical clearance, and retain the strict owner-scoped boundary on future APIs.

## Current Checkpoint — Exercise Selection Readiness

- Started from clean synchronized `develop` at 310082a. Reviewed current U.S.
  activity guidelines and CDC adaptation guidance. Documented why catalog
  source levels cannot supply exercise-specific suitability or dosage (762b631).
- Added a plain exact-ID readiness gate with distinct missing-preference,
  equipment, and movement-answer blockers. Every current metadata record retains
  `exercise_prescription_unreviewed`, including when the user reports no known
  limitation (06244aa). Unknown IDs and forged preference answers fail closed.
- Five focused checks and all 214 disposable PostgreSQL checks passed, none
  skipped, with migration round trips and owned-cluster cleanup. `pip check`
  and the offline catalog check passed. No schema, dependency, API, UI, or
  configured-database changes; browser checks were not repeated.
- Next: author and review exercise-specific suitability, dosage, rest, and
  alternatives before enabling any selection. The saved self-report is not
  clearance. Food composition still blocks automatic meal selection.

## Current Checkpoint — Strength-Day Options

- Started from clean synchronized `develop` at 37a81c5. Reviewed the U.S.
  Physical Activity Guidelines Advisory Committee report and CDC guidance.
  Documented the nonconsecutive-day boundary separately (dbf4fc7).
- Added a plain service that enumerates only pairs within explicitly available
  weekdays, with a recovery day across the Sunday/Monday boundary. It selects
  no pair and generates no sessions or exercise dosage (0e316de).
- Three focused checks and all 209 disposable PostgreSQL checks passed, none
  skipped; migration round trips and owned-cluster cleanup passed. `pip check`
  and the offline catalog check passed. No migration, dependency, API, UI, or
  configured-database change was made; browser checks were not repeated.
- Next: review exercise-specific suitability, dosage, alternatives, and the
  movement-limitation gate before generating a workout. An empty pair list is
  not filled with invented availability. Food composition still blocks automatic
  meal selection.

## Current Checkpoint — Movement Limitation Collection

- Started from clean synchronized develop at af2c20d. Reviewed official WHO
  and CDC activity guidance; documented the self-report and non-prescription
  boundary in docs/movement-limitations.md (69f4a1c).
- Added strict three-state plain validation (8ee183e), owner-scoped storage and
  migration 0009 with no default/backfill (5582b06), guarded GET/PUT API
  (eec8bd1), and private English collection page (65e1ab0). Each increment
  passed focused checks before its separate commit.
- Full disposable PostgreSQL suite passed 206 tests, none skipped, with
  downgrade/upgrade and model parity. `pip check` and offline catalogs passed.
  Synthetic browser flow verified profile-first redirect, blank-answer rejection,
  needs-adaptation save, and reload. Owned test assets were removed.
- Configured database revision 0008 and absent table were checked; additive
  migration 0009 was applied and its two columns verified using schema metadata.
  No real user rows or secrets were inspected. The bounded server was restarted
  on port 8000; live anonymous page/API guards and local asset passed.
- Next: review and implement exercise-specific eligibility and dosage rules
  before any generated workout. A saved `none_reported` answer is self-report,
  not clinical clearance. `unsure`, missing, and `needs_adaptation` must block
  automatic selection or lead to an adapted review path. Food composition
  remains insufficient for automatic meal selection.

## Current Checkpoint — Private Proposal Discovery

- Continued from clean synchronized develop at b8ba7d6 after reading all 18
  project-owned Markdown files and the frontend-design skill. Implemented
  owner-scoped, newest-first keyset pagination, 20 rows per page with a 21st
  existence check. Foreign/missing cursors fail without exposing records.
  Storage checks passed; commit 8842965.
- Added guarded `GET /api/calorie-proposals` with strict single-cursor query,
  allowlisted nested responses, and no owner/source snapshot fields. Focused
  API checks passed; commit c8f1aa6.
- Added `/calorie-proposals` with empty state, older-page navigation, and links
  from account, preview, and detail views. Owner/anonymous/cursor page checks
  passed; commit edb3c7b. Synthetic browser flow verified empty and populated
  lists, detail navigation, desktop/mobile fit, and no console warnings/errors.
- Complete disposable PostgreSQL regression: 187 tests, none skipped, with
  migration round trips. pip check and offline catalogs passed. No schema,
  dependency, configured user record, active target, or approval changed.
- Next: review the transactional approval boundary in detail before implementing
  it in separate schema, service, API, and UI increments. Preserve old proposals
  and enforce one active target/version per owner in PostgreSQL.

## Current Checkpoint — Pending Proposal Browser Flow

- Continued from clean synchronized develop at 76ed876 after reading all 18
  project-owned Markdown files and the frontend-design skill. Added a private
  `/calorie-proposals/{proposal_id}` review page, with anonymous redirect and
  identical 404 for another owner's or absent ID. Focused tests passed; committed
  separately as 0ce484e.
- Added an explicit **Save pending proposal** control after a successful preview.
  Editing clears the preview and save eligibility. Saving sends the magnitude
  only; the server revalidates and recomputes from current saved inputs. The
  result redirects to the owner-only snapshot page. Focused checks and a synthetic
  disposable browser flow passed; committed separately as 2b6c47a.
- Browser verification covered preview, save, redirect, reload, 390 px requested
  mobile viewport without horizontal overflow, and no console warnings/errors.
  The owned disposable tab, server, database, and synthetic account were removed.
  Full isolated PostgreSQL regression: 183 tests, none skipped, with migration
  round trips. pip check and offline catalog verification passed. No schema,
  dependency, configured user records, or active target changed.
- Next: a bounded private proposal list would make older drafts discoverable.
  Transactional approval, stale-input checks, one active target per owner, and
  version history are separate future increments. No approval is implemented.

## Current Checkpoint — 2026-11-05

- Continued from clean synchronized develop at e48855d after reading all 17
  existing Markdown files. Added docs/calorie-proposals.md, bringing the inventory
  to 18. The reviewed boundary, pending-only schema, transactional storage, and
  guarded create/read API were separate verified commits: 4d184d0, f7656ad,
  0b26d80, and e818b9a.
- A proposal snapshots current owner profile, goal, energy choices, unrounded
  calculation, and pinned versions. Creation locks/revalidates current rows;
  prior snapshots remain intact. SQL permits only pending status. The API accepts
  only an explicit adjustment magnitude and returns nine allowlisted fields.
- Two schema, three storage, and three API checks passed independently. Full
  isolated PostgreSQL regression: 181 tests, none skipped, with migration round
  trips. pip check and offline catalog check passed. No dependencies/UI changed.
- The configured database was at 0006 with no proposal table. Additive migration
  0007 was applied explicitly and verified; no real user records were read/written.
- Started the capped loopback server on port 8000. A live anonymous proposal
  POST with exact Origin returned 401, with privacy headers and no Server header.
- Next: explicit browser save/review of pending proposals, then separately
  transactional approval, active-plan uniqueness, and version history. No active
  calorie target or plan exists yet.

## Previous Preview UI Checkpoint — 2026-11-04

- Continued from clean synchronized develop at dad6d1f after reading all 17
  project-owned Markdown files. Added `/calorie-preview` as an authenticated,
  explanatory form for the existing API. The amount is blank by default; no
  browser storage, query value, target write, or plan approval is involved.
- Page guards and prerequisite states passed two focused checks. A synthetic
  disposable browser flow verified profile-first redirect, goal/energy collection,
  +200 kcal preview, edit-time stale clearing, reload disappearance, and mobile
  width without overflow or console errors. The test cluster/account were removed.
- The full isolated PostgreSQL suite passed 173 tests with no skips and migration
  round trips. pip check passed. No dependency/schema change or configured user
  database access was made. UI increment: d7f70f6.
- Next: review proposal persistence and transactional approval/version history as
  separate small increments. Do not activate a target from a transient preview.

- Resumed from clean, synchronized develop at cbb64c0 after reading all 16 Markdown
  files. New docs/calorie-preview.md brings the inventory to 17.
- Reviewed calorie-preview evidence and authored experimental bounds, then added
  explicit-request preview arithmetic and a protected single-field POST API.
  No universal offset, nutritional adequacy, outcome, or approval is inferred.
- Service requires revalidated current profile/energy choices and original goal
  semantics. The API reads all three inputs in one owner-scoped SQL snapshot,
  retains seven allowlisted preview fields, and writes no target, goal, or plan.
- Latest implementation: 589bb99, after policy review 4d50a97 and service b76ecfa.
  Development remains on develop; master remains at a8ddfd9.
- Previous API result: 171 complete isolated PostgreSQL tests passed, none skipped;
  eight service and five API checks passed independently. Migration round trips,
  pip check, and offline catalogs passed. No schema/dependency changes were made.
- Expected database revision remains 0006; configured database/private records
  were not accessed. Browser checks and the historical advisory audit were not
  repeated because no UI/dependencies changed.
- No listeners were observed on 8000/8001 at startup. The canonical bounded
  launcher is now running on 127.0.0.1:8000. Live login returned 200; preview POST
  without Origin 403 and anonymous same-Origin POST 401, with privacy headers.
- The explanatory preview UI is complete. Separately reviewed proposal
  persistence and transactional approval/version history remain before activation.
  Exercise prescription rules/limitations and food composition evidence remain
  prerequisites for automatic workout/meal plans.

## Previous Session Handoff — 2026-10-31

Next planned continuation: 2026-11-01 (Asia/Seoul), when the user resumes work.
Before starting the next feature, discover and read every project-owned Markdown
file, including new files added after this checkpoint. Follow the inventory and
startup rules below and in AGENTS.md; then inspect Git status and user changes.

- Completed: authenticated multi-user accounts, private basic profiles, stable
  weight goals, training preferences, food preferences, and custom meal times.
- Security: shared session/origin guards, strict input/output contracts,
  owner-scoped persistence, bounded requests/responses, and rate/resource limits.
  Local login remains active; OAuth is deferred by the user's choice.
- Catalogs: 6 pinned exercise metadata records and 4 USDA nutrient records,
  source/license evidence, complete equipment filtering, exact-ID lookup,
  gram-based scaling, and explicit offline evidence verification.
- Latest verification: 116 complete isolated PostgreSQL tests passed, none skipped;
  17 are catalog checks. Migration revision remains 0005. The dependency advisory
  audit remains the historical 2026-10-29 snapshot.
- Git checkpoint: implementation d49579e, verified catalog documentation fc89ac6;
  both were pushed to origin/develop. The working tree was clean before this
  documentation-only handoff. Master remains at a8ddfd9.
- Next increment: review food ingredient/diet/allergen composition evidence and
  bounded allergy-name mapping. Keep current nutrient-only food records blocked
  from automatic selection. Review missing calculation inputs and methods before
  daily targets, and prescription rules/limitations before workout generation.
- This handoff changes documentation only; application tests were not rerun.
  No automatic task or scheduled continuation was created. Runtime availability
  must be checked again when work resumes.

## Read Before Continuing

Before editing code in any resumed session, read AGENTS.md, this file, README.md,
and every project-owned Markdown file under the repository, including new files
added later. Exclude .git, .venv, caches, and third-party dependency directories.
Discover the current Markdown inventory rather than relying only on this list:

```bash
rg --files --hidden -g '*.md' -g '!.git/**' -g '!.venv/**' -g '!.cache/**'
```

Current documentation:
- [Development rules](AGENTS.md)
- [Setup and current features](README.md)
- [Architecture](docs/architecture.md)
- [Environment and pinned versions](docs/environment.md)
- [Database and migrations](docs/database.md)
- [Authentication](docs/authentication.md)
- [Basic profiles](docs/profiles.md)
- [Weight goals](docs/goals.md)
- [Training preferences](docs/training-preferences.md)
- [Food preferences](docs/food-preferences.md)
- [Catalog seeds](docs/catalogs.md)
- [Allergy-name resolution](docs/allergen-names.md)
- [Adult energy estimation](docs/energy-estimation.md)
- [Calorie preview scope](docs/calorie-preview.md)
- [Pending calorie proposals](docs/calorie-proposals.md)
- [Movement limitation collection](docs/movement-limitations.md)
- [Security boundaries](docs/security.md)
- [Verification history](docs/verification.md)

AGENTS.md and this handoff describe the latest agreed state. Some documents retain
earlier milestone observations: the 7-test and 29-test results are historical;
the latest complete working-tree suite passed 206 tests on 2026-11-06. If documents disagree, inspect Git
history and current code before proceeding. Do not silently assume which is right.

## Confirmed Working State

The application supports account registration, sign-in/sign-out, private session
identity, and a basic private profile containing age, height, weight, and IANA time
zone, gain/loss/maintenance weight goals, and private training preferences.
Private food preferences and custom local meal schedules are implemented.
Six sourced exercise metadata records and four USDA nutrient seeds are implemented.
Bounded exact allergy-name resolution and explicit unresolved-name blockers are
implemented. Explicit multi-portion nutrient totals and reviewed adult energy
input/calculation services are connected to private energy preference storage,
strict APIs, and explicit browser onboarding. Bounded explicit-request calorie
previews are available in a plain service, guarded API, and temporary browser UI.
Pending calorie proposals are saved through a guarded API and explicit browser
action, then found in a private paged list and reviewed at a saved URL; product composition
evidence and plans remain pending. Explicitly approved calorie targets and a
private movement limitation self-report are now available.

| Area | Completed behavior |
| --- | --- |
| Foundation | FastAPI composition, Jinja2 pages, local HTML/CSS/JavaScript, responsive English UI, web-only health endpoint |
| Persistence | Explicit PostgreSQL configuration, SQLAlchemy transactions, connection check, reviewed Alembic migrations, no SQLite fallback or startup schema creation |
| Registration | Canonical unique usernames, input rules, salted Argon2id password hashes, generic failures without input/credential exposure |
| Sessions | Random 32-byte tokens, SHA-256 digests in storage, 24-hour expiry, login rotation, logout revocation, HttpOnly/host-only/SameSite cookies |
| Guards | Shared same-origin write checks and server-derived account identity; browser user_id, role, or forged Bearer values do not establish identity |
| Validation | Strict Pydantic request/response contracts, unknown-field rejection, no coercion, bounded UTF-8 JSON, duplicate-key/non-finite/compressed-body rejection |
| Allergy-name resolution | Nine reviewed groups/15 exact English terms, shared normalization, immutable results, preserved unknowns, unchanged ingredient/composition blockers, offline checks |
| Adult energy onboarding | Versioned DRI 2023 estimate from one owner-scoped snapshot; explicit stored choices, strict guarded APIs, responsive form, uncertainty/scope checks, no saved calorie target |
| Calorie preview | Explicit requested magnitude, authored caps/scope, stable goal semantics, one owner-scoped input snapshot, strict guarded API, temporary browser result; no target or plan writes |
| Calorie proposals and targets | Immutable owner-scoped proposal snapshots, explicit approval with stale checks, migration 0008, one active target per owner, bounded private version history |
| Movement limitations | Explicit three-state self-report, migration 0009, private guarded API and browser form; no workout or medical clearance |
| Portion totals | Exact-ID gram rows, bounded input, retained raw/cooked identity, immutable contributions, missing nutrients preserved independently |
| Catalog seeds | Six pinned exercise records, complete equipment requirements, four sourced nutrient records, raw/cooked identity, exact-ID lookup, gram scaling, explicit blocked-food readiness, offline evidence check |
| Food preferences | Explicit allergy states and bounded names, diet, spending style, preparation allowance, custom local meal times, private atomic storage, guarded API, responsive form |
| Training preferences | Self-reported experience/activity, explicit equipment, Monday-based weekdays, bounded duration, owner-scoped atomic storage, strict API, responsive form |
| Weight goals | Server-selected starting snapshot, gain/loss/maintenance rules, one owner-scoped current goal, guarded API, responsive form, concurrent-retry protection |
| Basic profile | Plain Python validation, one owner-keyed profile per user, atomic saves, SQL bounds, protected API, responsive form, saved-value reload |
| HTTP controls | API/login rate limits, Retry-After, body/metadata/response bounds, safe response-validation errors, proxy-header rejection, local server limits |
| Database budgets | At most 10 pool connections, 3-second checkout wait, 5-second connection/statement bounds, 2-second lock bound |
| Browser privacy | Local assets, CSP, no-store, no-referrer, frame denial, same-origin policies, no access logging in the canonical launcher |
| Test isolation | Disposable socket-only PostgreSQL clusters, synthetic fixtures, migration round trips, unique browser-test cookie namespaces |

The profile's supported bounds are application input limits: age 18–120,
height 50–300 cm, weight 20–500 kg. These are not medical reference ranges.

## Database and Runtime Checkpoint

- The user supplied DATABASE_URL in the ignored local .env. Never print, copy into
  documentation, overwrite, or commit that value.
- The configured database connection was verified. Migration 0001 created users
  and login_sessions; migration 0002 added profiles; migration 0003 added goals;
  migration 0004 added training preferences; migration 0005 added food preferences.
  Migration 0006 adds explicit energy preferences. Migration 0007 adds pending
  calorie proposals. Migration 0008 adds approved calorie target versions;
  migration 0009 adds movement limitation answers. All were applied explicitly.
- Current expected migration revision: 0009. Existing accounts were preserved.
- Synthetic browser accounts and profiles were created only in disposable test
  clusters; those clusters were stopped and removed.
- The main local server was left running at http://127.0.0.1:8000. Do not assume
  its process survives until the next session or stop an unrelated process.
- Canonical launcher: `.venv/bin/python -m backend` from the repository root.
- Useful routes: /register, /login, /account, /profile, /goal, /training-preferences, /movement-limitations, /food-preferences, /energy-preferences, /calorie-preview, /calorie-proposals, /calorie-targets, /health.
- APIs: POST /auth/register, POST /auth/login, GET /auth/me, POST /auth/logout,
  GET/PUT /api/profile, GET/PUT /api/goal, GET/PUT /api/training-preferences,
  GET/PUT /api/movement-limitations, GET/PUT /api/food-preferences,
  GET/PUT /api/energy-preferences, GET /api/energy-estimate,
  POST /api/calorie-preview, GET/POST /api/calorie-proposals,
  GET /api/calorie-proposals/{proposal_id}, POST approval by proposal ID,
  and GET active/history calorie target reads.

## Verification Already Performed

Latest complete application check:

```bash
.venv/bin/python scripts/test_postgres.py
```

Latest result: 206 working-tree tests passed, none skipped (2026-11-06). Coverage includes account/session isolation,
expiry/rotation/revocation, ownership and mass-assignment attempts, strict input,
profile persistence, SQL constraints/timeouts, rate limits, slow/chunked requests,
proxy spoofing, response leak prevention, and migration/model parity.

`pip check` passed. PyPA pip-audit 2.10.1 checked all 29 pinned packages against
the PyPI advisory service on 2026-10-29 and reported no known vulnerabilities.
The snapshot is [docs/dependency-audit.json](docs/dependency-audit.json). This does
not establish complete security; advisory data and dependency versions can change.

Browser checks used synthetic data: registration → sign-in → basic profile → save
→ reload → invalid time-zone update → reload → logout. Values persisted and the
invalid update preserved the old profile. Desktop/mobile layouts were inspected.
Live HTTP checks confirmed no Server header, no-store responses, and rejection
of spoofed X-Forwarded-For headers. Details are in docs/verification.md.

The 2026-10-29 and end-of-day 2026-10-30 handoffs were documentation-only.
The latest 2026-11-05 implementation passed the complete working-tree suite. Re-run relevant
checks when code or runtime configuration changes.

## Git Checkpoint and Completed Increments

Repository: https://github.com/mukhammaddiyor01/trainAI

The original 2026-10-29 handoff followed 0682f78 and was committed as dfe7b23.
The 2026-10-30 handoff is a1a045d; the training-preference checkpoint is 335862a.
The food-preference checkpoint is b5d4a3c; catalog documentation is fc89ac6,
followed by handoff dd69dc4. Allergy readiness handoff is f5b59ce. The latest
implementation is edb3c7b on develop, after proposal discovery storage/API
commits 8842965 and c8f1aa6. The earlier proposal API is e818b9a, after boundary/schema/storage
commits 4d184d0, f7656ad, and 0b26d80. The prior preview API is 589bb99 after policy/service
increments 4d50a97 and b76ecfa. The energy onboarding handoff is cbb64c0;
its initial service handoff is ca710a4, and the portion checkpoint is da04b5a.
Master remains at a8ddfd9, the initial web setup. Subsequent work belongs only on
develop. Each verified milestone ends with a separate documentation checkpoint.

| Commit | Completed increment |
| --- | --- |
| fb0fe5e | Development rules committed before application code |
| a8ddfd9 | Verified FastAPI web foundation |
| 32da617 | Explicit PostgreSQL connection management |
| b7c3842 | Account and login-session migrations |
| bf97609 | Account validation and Argon2 password hashing |
| 113c269 | Persistent authenticated identities and expiring sessions |
| cfec531 | Protected authentication HTTP endpoints |
| 461e8b6 | Registration/sign-in/account screens |
| b7318d2 | Strict authentication request and response schemas |
| 5f17e45 | Shared identity and origin guards |
| bed4080 | Bounded rolling-window credential throttling |
| c26a0bb | HTTP resource bounds and sanitized response failures |
| b858810 | Plain Python basic-profile validation |
| 12da5f9 | Clean rejection of oversized profile integers |
| d2097f5 | Owner-scoped profile persistence and migration 0002 |
| 4e70c18 | Protected profile API and strict ownership validation |
| abfed38 | Responsive private profile form |
| 6e4f6e8 | Separate cookie namespaces for disposable browser tests |
| bbce96b | Bounded database pool waits and verified SQL timeouts |
| 0682f78 | Security/profile verification and dependency-audit documentation |
| dfe7b23 | Completed-work record and mandatory Markdown reading procedure |
| d211438 | Plain gain/loss/maintenance goal rules |
| 0430a53 | Explicit targeted isolated PostgreSQL checks |
| 5005558 | Stable owner-scoped goal snapshots and migration 0003 |
| fcd81ac | Strict guarded goal API |
| 15b413e | Responsive goal onboarding and saved context |
| e5ce7d5 | User-selected 8-character password policy across all layers |
| 222f637 | Verified goal milestone, resolved password decision, and next preference steps |
| a1a045d | End-of-day handoff and next-session checklist |
| fba243c | Plain training-preference rules and immutable selections |
| a2c320d | Owner-scoped preference storage and migration 0004 |
| bbc60c9 | Guarded preference API, strict validation, and request bounds |
| a5352bb | Responsive preference onboarding and saved selections |
| 335862a | Verified training-preference checkpoint and next food inputs |
| d79209d | Plain food-preference rules and explicit allergy states |
| 9fd6e57 | Private food-preference storage and migration 0005 |
| bb5a2d0 | Strict guarded food-preference API and allowlisted responses |
| bfc4c4d | Food onboarding and editable local meal times |
| b5d4a3c | Verified food-preference checkpoint and next catalog inputs |
| 7755ab0 | Pinned exercise seeds and complete equipment validation |
| ec3355b | Sourced USDA nutrients and explicit unknown composition |
| a4436f8 | Exact catalog lookup, gram scaling, and readiness boundaries |
| 135a9ff | Verified official USDA API provenance links |
| 6175ce8 | Explicit offline source-evidence verification |
| d49579e | Reject prepared food nutrient/name drift against retained source |
| fc89ac6 | Verified catalog milestone and planning-readiness checkpoint |
| dd69dc4 | October 31 completed-work handoff and required next-session reading |
| 9179c9e | Bounded reviewed allergy-name vocabulary and shared normalization |
| 7d3ade6 | Preserve unresolved allergy names in food-readiness checks |
| 3350355 | Offline registry validation and pending composition counts |
| f5b59ce | Verified allergy-name readiness and composition-review handoff |
| 3102a4e | Composition-source review outcome and product evidence requirements |
| 3ed98b3 | Bounded multi-portion nutrient totals and focused regression tests |
| da04b5a | Verified portion-total handoff and next calculation-input review |
| 906e1c8 | Reviewed adult energy method, source coefficients, and explicit input scope |
| f57b3e7 | Strict immutable energy calculation preferences without defaults |
| 14b5845 | Versioned adult DRI 2023 estimate with scope checks and independent fixtures |
| ca710a4 | Verified adult energy services and private-collection handoff |
| e6c2fd2 | Private energy preferences and additive migration 0006 |
| 96ebe4c | Strict guarded three-field energy-preference API |
| d8acc04 | Owner-scoped current-input estimate API and one-snapshot read |
| 1e55091 | Explicit responsive energy form and saved estimate view |
| cbb64c0 | Verified private energy onboarding and migration checkpoint |
| 4d50a97 | Calorie-preview evidence review and authored application limits |
| b76ecfa | Explicit bounded calorie preview service without target activation |
| 589bb99 | Guarded preview API and single-snapshot owner inputs |
| d7f70f6 | Explicit calorie preview browser flow |
| e48855d | Verified preview UI handoff |
| 4d184d0 | Pending proposal storage and approval boundary |
| f7656ad | Pending-only proposal table and migration 0007 |
| 0b26d80 | Locked owner-scoped proposal snapshot storage |
| e818b9a | Strict guarded pending proposal create/read API |
| 0ce484e | Private pending proposal review page and owner isolation |
| 2b6c47a | Explicit preview-to-pending-save browser action |
| b8ba7d6 | Verified pending proposal browser-flow handoff |
| 8842965 | Bounded owner-scoped pending proposal keyset storage |
| c8f1aa6 | Guarded allowlisted pending proposal list API |
| edb3c7b | Private saved proposal list and navigation |

## Historical Password Edit — Resolved on 2026-10-30

During the 2026-10-29 handoff, an uncommitted edit lowered the service minimum
from 15 to 8 while the HTTP schema and UI still required 15. The edit was preserved.
On 2026-10-30, the user explicitly selected an 8-character minimum. Service, schema,
and rendered forms now use shared 8/128 constants. The policy fix includes an
8-character registration/login check and 7-character rejection. No password-rule
edit remains pending. The previous 53-test result remains a historical snapshot.

## Decisions to Preserve

- Speak Uzbek with the user; keep code, interface, comments, commits, and project
  documentation in English.
- Verify and commit each small coherent logic change before starting the next.
  Do not combine services, migrations, API behavior, and UI into one large commit.
- Use only feat: and fix: prefixes. Push authorized completed work to develop;
  do not advance master without a new explicit instruction.
- Support multiple users. Every private operation requires server-side identity
  and owner-scoped persistence, not just a logged-in browser.
- Use metric units, explicit user time zones, Monday week boundaries, and
  customizable meal schedules as features arrive.
- OAuth is explicitly deferred. Keep local login; do not configure providers,
  create OAuth credentials, or claim social login works.
- Current rate limiting is per-process local memory. Public deployment and paid
  cloud training remain outside the authorized scope.
- Do not modify reference projects, expose private data, fabricate progress, or
  claim that the four-field basic profile is sufficient to generate a plan.

## Session Progress — 2026-10-30

- Read all 10 existing project Markdown documents before implementation and
  inspected the branch, history, and local password-rule diff.
- Preserved the local 8/15 mismatch until the user selected 8. The authorized
  policy fix now shares limits across service, schema, and UI.
- Added plain Python gain/loss/maintenance goal rules and immutable goal values.
  Three targeted rule tests passed. These checks do not claim the full application
  suite passes with the unrelated password edit still present.
- Added an explicit --pattern option to the isolated PostgreSQL runner. Its
  default remains full discovery. Two targeted profile-storage checks and the
  migration round trip passed; this is not a full-suite result.
- Added migration 0003 and owner-scoped goal storage with profile locking and
  stable starting-weight snapshots. Five targeted PostgreSQL checks passed,
  including concurrent retries, constraints, and migration/model parity.
- Added the protected strict goal API. Four targeted HTTP/ownership checks
  passed, covering missing profiles, forged owner/starting-weight fields,
  two-user isolation, invalid update rollback, and maintenance without a target.
- Added the responsive goal page and profile/account navigation. Two targeted
  page tests passed. Browser checks confirmed profile-first onboarding, invalid
  target feedback, save/reload, stable snapshots after a profile-weight change,
  maintenance without a target, and mobile layout. Synthetic test data was removed.
- Goal rules, persistence, API, and UI are now implemented. All 67 tests passed
  against exact committed snapshot 15b413e, excluding the then-pending local
  password edit. After the authorized 8-character policy fix, all 68 working-tree tests passed
  in the isolated PostgreSQL runner, with no skipped checks.
  Goals do not generate a plan, calorie target, or guaranteed date.
- Applied migration 0003 explicitly to the configured database, preserving users
  and profiles. The local runtime was restarted with the current code; anonymous goal-page/API
  access and the rendered 8-character minimum were checked on the live server.

## Session Progress — 2026-10-31

- Read all 11 existing project Markdown files before implementation; develop was
  clean and synchronized with origin/develop at a1a045d.
- Added plain Python training-preference validation, immutable values, and
  explicit application bounds. Four targeted service tests passed, covering
  malformed collections, duplicates, strict types, and detached input values.
  No activity multipliers or exercise recommendations are computed.
- Preference rules committed as fba243c. Added owner-scoped storage and reviewed
  migration 0004. Four targeted disposable PostgreSQL tests passed, covering
  round trips, two-owner isolation, concurrent retries, SQL bounds, and model
  parity; migration downgrade/upgrade also passed in the disposable cluster.
  Persistence committed as a2c320d. The configured real database is still at 0003.
- Added GET/PUT /api/training-preferences with shared guards, a 4096-byte body
  cap, strict schemas, and five-field responses. Five targeted tests passed,
  including two-user isolation, invalid-update preservation, malformed/oversized
  input, owner/role injection, and revoked access. API committed as bbc60c9.
- Added the responsive English preference form and navigation. Two targeted page
  tests passed. Browser verification confirmed profile-first onboarding, empty-day
  rejection, bodyweight save/reload, equipment/duration edits, stale-success
  clearing, desktop/mobile layouts without horizontal overflow, and logout.
  Synthetic records and the disposable cluster were removed.
- All 83 tests passed with no skips in isolated PostgreSQL, including migration
  round trips. UI committed as a5352bb.
- After confirming revision 0003 and no table conflict, explicitly applied the
  additive migration 0004 to the configured database. No existing tables were
  modified and no synthetic records were written there. `pip check` passed.
- Started the canonical loopback runtime and verified anonymous page/API guards,
  script delivery, no-store responses, and absent Server headers. The local
  process was left running; verify availability again next session.

## Food-Preference Continuation — 2026-10-31

- Read all 12 existing Markdown files and confirmed a clean develop at 335862a.
- Added plain food-preference rules and immutable values: explicit allergy status,
  bounded reported names, diet, spending style, preparation time, and custom
  local-clock meal times. Five targeted rule tests passed. No prices, calorie
  targets, food safety assessment, or meal plans are computed.
- Rules committed as d79209d. Added owner-scoped atomic persistence and additive
  migration 0005. Four targeted PostgreSQL tests and disposable migration round
  trips passed, covering SQL bounds, allergy consistency, two-owner isolation,
  replacement, concurrent retries, and metadata parity. The configured database
  remains at 0004. Storage committed as 9fd6e57.
- Added the guarded six-field food-preference API with an 8192-byte request cap.
  Five targeted tests passed: exact Origin/session guards, owner isolation,
  strict fields/types, redacted errors, canonical responses, invalid-update
  preservation, and malformed/oversized JSON. API committed as bb5a2d0.
- Added the English food-preference form, conditional reported-name field, local
  meal-time editor, profile-zone context, and account/training navigation. Fixed
  the template conditional caught by the initial page check; both page tests
  then passed, including reported-name HTML escaping.
- Browser checks used synthetic data: unsure/listed/none_reported transitions,
  duplicate-name rejection, canonical save/reload, explicit allergy-list clearing,
  meal-time add/remove bounds, stale-success clearing, and logout. Desktop/mobile
  layouts had no horizontal overflow; console inspection returned no warnings or
  errors. Temporary test records and the owned cluster were removed.
- All 99 application tests passed, none skipped, with isolated PostgreSQL and
  migration round trips. UI committed as bfc4c4d.
- Explicitly applied additive migration 0005 after verifying revision 0004 and
  no table conflict; existing tables were not modified. No synthetic data was
  written to the configured database. `pip check` passed.
- Restarted the owned loopback runtime with food routes. Anonymous page/API
  guards, local script delivery, no-store responses, and absent Server headers
  passed live checks. Dependencies were unchanged; advisory audit not rerun.

## Catalog Continuation — 2026-10-31

- Read all 13 existing Markdown files; develop was clean at b5d4a3c.
- Verified the exercise source's pinned commit and Unlicense dedication. Added
  six metadata seeds with retained source/license evidence, strict local loading,
  plain immutable values, and complete equipment requirements. Bench/bar needs
  omitted by upstream single labels were recorded explicitly.
- Four targeted catalog tests passed, covering provenance, equipment subsets,
  malformed metadata, duplicate IDs, JSON ambiguity, and resource bounds.
  This is not an exercise prescription. Exercise increment committed as 7755ab0.
- Retrieved four public USDA SR Legacy nutrient records with exact descriptions,
  100-g edible basis, raw/cooked distinctions, source IDs, retained responses,
  retrieval dates, CC0-1.0 provenance, and SHA-256 evidence. Missing composition,
  diet, and allergen metadata remain unknown; no automatic food selection is
  enabled. Five targeted tests passed for values/units, unknowns, identity,
  malformed records, and corrupt evidence. Food increment committed as ec3355b.
- Added exact-ID lookup, explicit gram scaling with preserved unknown nutrients,
  and readiness blockers for unresolved composition/diet/allergen metadata and
  allergy status/mapping. All current foods remain blocked from automatic
  selection. Five targeted use-rule tests passed. No plans or daily targets exist.
  Use-rule increment committed as a4436f8.
- Source-link verification found USDA web detail routes returned 404. Replaced
  them with the documented, successfully retrieved official API resource URLs
  using USDA's public DEMO_KEY. Five food-source tests passed after correction;
  runtime catalog loading remains offline. Source-link fix committed as 135a9ff.
- Added explicit offline catalog verification with exercise source-evidence
  parity and food snapshot digests. Two operator tests passed, including denied
  sockets and an unusable DATABASE_URL. The command reports 6 exercise and 4
  food nutrient records while clearly stating food selection is unavailable.
  Operator-check increment committed as 6175ce8.
- All 16 catalog checks passed; the complete isolated PostgreSQL suite passed
  115 tests, none skipped, including migration round trips. `pip check` passed.
  No dependencies/schema/UI/HTTP changes were introduced; configured migration
  remains 0005. The user database was not used, and browser/advisory checks were
  not repeated for this backend/data-only milestone.
- Strengthened food loading to compare identity, nutrient IDs, units, and amounts
  against the retained response, beyond matching its digest. A new regression
  rejects edited prepared values/names even when the original source hash stays
  unchanged. Six targeted food tests and the offline check passed. Fix committed
  as d49579e. All 17 catalog checks and the final complete 116-test suite passed,
  none skipped; the extra full run followed the source-parity change.

## Allergy-Name Continuation — 2026-11-02

- Read all 14 existing project Markdown files before implementation; develop was
  clean and synchronized with origin/develop at dd69dc4.
- Reviewed FDA Edition 5 and its current FAQ, and compared the evidence scope
  with the nutrient-only USDA records. A labeling reference does not establish
  food ingredient composition or allergy safety for those generic records.
- Added a deliberately bounded nine-group/fifteen-name English resolver using
  shared saved-name normalization, immutable versioned results, and preserved
  unknown names. Four targeted mapping tests and five existing food-rule tests
  passed. No fuzzy matching, translation, diagnosis, or food approval is performed.
  Resolver increment committed as 9179c9e.
- Integrated exact-name resolution into food readiness. Unsupported/partially
  recognized lists add allergy_names_unresolved; recognized names still retain
  the separate ingredient-mapping and food-composition blockers. Two new
  readiness regressions and all five original catalog-use tests passed. All
  current foods remain blocked; no personal data, API, or schema changed.
  Readiness increment committed as 7d3ade6.
- Inspected all four retained USDA records: no ingredient declaration or
  root-level allergen fields are present. No composition approval was inferred.
- Extended offline checks with registry ambiguity rejection, 9-group/15-term
  counts, mapping version, and 4 pending composition reviews. Five resolver and
  three operator tests passed; offline checks still work with sockets denied
  and DATABASE_URL unavailable. Offline-check increment committed as 3350355.
- The complete isolated PostgreSQL suite passed 124 tests, none skipped,
  including migration round trips. `pip check` passed. The configured database
  was not used; no dependency/schema/UI/HTTP changes were introduced. Browser
  and historical advisory checks were not rerun for this backend-only increment.
- A read-only startup check found no listener on port 8000. No server was
  started/stopped; the ambient port-8001 browser tab was not used or modified.

## Portion-Arithmetic Continuation — 2026-11-02

- Read all 15 project-owned Markdown files before implementation and confirmed
  clean, synchronized develop at f5b59ce.
- Rechecked USDA's official data-type comparison/API guide and all four retained
  snapshots. Recorded the composition review outcome as insufficient evidence,
  with per-source observations and explicit evidence requirements for a future
  product import. No nutrient-only record was approved or altered.
- Next small increment: bounded exact-ID multi-portion nutrient totals. This
  arithmetic is independent of food eligibility and personal daily targets.
- Composition-review decision committed separately as 3102a4e.
- Added nutrition_for_portions: 1–50 explicit (food ID, grams) rows, exact catalog
  lookup, existing positive finite gram bounds, source-based scaling, and fsum
  totals. Repeated rows are additive; raw/cooked IDs and individual contributions
  are retained in immutable results. Missing nutrient values propagate only to
  that nutrient total; empty input does not fabricate zero intake.
- Seven new portion-total tests and all seven existing use-rule/six food-catalog
  tests passed (20 targeted checks). Includes unknown-ID rejection without
  skipping rows, malformed/oversized collections, invalid masses, missing-vs-zero
  values, detached immutable results, and unchanged food-selection restrictions.
- This is plain offline arithmetic only, with no saved meal, recommendation,
  personal target, HTTP contract, schema, UI, or dependency change.
- Service increment committed as 3ed98b3. The full isolated PostgreSQL suite
  passed 131 tests, none skipped, with migration round trips and owned-cluster
  cleanup. pip check and explicit offline catalog verification also passed.
- No configured database access, migration, dependency, UI, or HTTP change was
  made. No server was started/stopped or browser check/advisory audit repeated.
- Next: reviewed calculation methods and required missing inputs before personal
  targets; separately supported product composition before automatic food selection.

## Energy-Method Continuation — 2026-11-02

- Read all 15 existing project-owned Markdown files before implementation; clean
  develop was synchronized at da04b5a. A read-only port-8000 check found no listener.
- Reviewed National Academies 2023 Table 5-16 and Health Canada's adult equations,
  units, and whole-day PAL definitions. Selected direct adult EER rather than
  applying unreviewed activity factors to resting energy. Documented explicit
  coefficient/activity/context inputs, source boundaries, and application scope
  in docs/energy-estimation.md before implementing calculations.
- Method/source review committed separately as 906e1c8.
- Added explicit immutable energy preferences: equation sex, whole-day activity
  category, and calculation context. No defaults/inference; unsure and excluded
  contexts remain representable without implying calculation eligibility.
- Four targeted rule tests passed, including all 75 supported combinations,
  missing/malformed/coercible inputs, training-label rejection, exact choices,
  redacted errors, and immutable unsure values. No estimate is computed yet.
- Input-rule increment committed as f57b3e7. Added the versioned adult EER
  service with all eight reviewed equations, current-profile validation, age-19
  boundary, explicit context/unknown checks, and nonpositive-result rejection.
  The output keeps method/selection metadata and unrounded kcal/day values.
- Eight targeted estimate tests passed, including independent fixtures for all
  equations, fractional values, all 67 uncertain/excluded choice combinations,
  age 18/19, forged dataclass values, current weight, time-zone independence,
  immutable results, and offline operation. No gain/loss offsets, food selection,
  plans, storage, API, or browser behavior were introduced.
- Calculation increment committed as 14b5845. All 143 isolated PostgreSQL tests
  passed, none skipped, with migration round trips and owned-cluster cleanup.
  pip check and the offline catalog check passed. No configured database access,
  schema/dependency/HTTP/UI change, server restart, browser check, or advisory
  audit was performed. No calorie target or plan was created.
- Next: private energy preference storage and reviewed migration, followed by
  guarded API and explicit input UI before any user-facing estimate.

## Energy-Onboarding Continuation — 2026-11-02

- Read all 16 existing Markdown files and confirmed clean develop at ca710a4.
- Added additive migration 0006 and one energy_preferences row per profile,
  with no defaults/backfill. Exact non-null SQL choices preserve unsure and
  excluded contexts. Atomic complete-row upserts return validated plain values.
- Four targeted disposable PostgreSQL tests passed: all 75 choice combinations,
  owner isolation, invalid-update preservation, concurrent complete selections,
  SQL bounds/nulls/foreign key/cascade, and model/migration parity. Disposable
  migration round trips passed. Configured database not used at this increment.

- Storage increment committed as e6c2fd2. Added GET/PUT /api/energy-preferences
  with shared identity/Origin guards, a 2048-byte JSON cap, exact three-field
  strict input/response schemas, and profile-first writes. Five targeted API
  checks passed in disposable PostgreSQL, covering two-user isolation, owner and
  calculated-field injection, revoked access, malformed/oversized JSON, redacted
  errors, and invalid-update preservation. Migration round trips passed.

- Preference API committed as 96ebe4c. Added read-only /api/energy-estimate,
  with a single owner-scoped joined profile/preference query and four-field
  strict response. Inputs are revalidated; missing inputs return 404 and scope
  exclusions return 409. Estimates are recomputed from current weight, without
  saved calorie targets or goal-baseline substitution.
- Four targeted estimate API tests passed in disposable PostgreSQL, including
  identity/query spoofing, two-owner isolation, current-weight vs goal snapshot,
  response allowlisting, uncertainty/context/age/nonpositive exclusions, and
  revoked access. Disposable migration round trips passed.

- Estimate endpoint committed as d8acc04. Added /energy-preferences with explicit
  choices, source/category guidance, saved current-profile estimate or truthful
  unavailable state, account/food navigation, local styles/scripts, and stale
  success/result clearing. Reused existing palette/type/form patterns after
  reading frontend-design. Two targeted page tests passed in disposable PostgreSQL.
- Synthetic browser flow passed: registration/sign-in, profile-first redirect,
  profile save, empty choices, unsure save/reload, eligible estimate save/reload,
  clinical exclusion, edit-time stale-result clearing, category-guide disclosure,
  and logout protection. No horizontal overflow at inspected effective widths
  355 and 1164 CSS px (requested 390/1280); no console warnings/errors. Viewport
  overrides reset. Only the owned disposable browser instance was used.
- UI increment committed as 1e55091. Full disposable PostgreSQL regression passed
  158 tests, none skipped, with migration round trips and cleanup. pip check and
  offline catalogs passed. The owned browser test cluster/data/tab were removed.
- Verified configured revision 0005 and no energy_preferences conflict; applied
  additive migration 0006 and checked its four columns. Existing records were
  not modified and no synthetic data was written to the configured database.
- Started the canonical bounded loopback server on port 8000. Live login/script
  checks returned 200, anonymous energy page 303 to login, and both energy APIs
  401, all with no-store and no Server header. A sandbox-restricted first probe
  was retried successfully with authorized local network access.
- No new dependency or advisory audit. Runtime remains available; prescriptions,
  plans, and food selection remain outside this completed onboarding increment.

## Calorie-Preview Continuation — 2026-11-04

- Read all 16 project-owned Markdown files; develop was clean and synchronized
  at cbb64c0. No listener was observed on ports 8000/8001 during the startup check.
- Reviewed official NICE/NHS/NIDDK guidance and recorded source limitations and
  authored product bounds before implementation in docs/calorie-preview.md.
  The preview requires an explicit requested adjustment; no universal offset,
  clinical safety, nutrient adequacy, completion date, or approval is inferred.
- Policy review committed as 4d50a97. Added plain explicit-request previews with
  strict magnitude/direction checks, current DRI estimate, saved-goal revalidation,
  BMI scope, relative/absolute caps, and result floor. Excess requests are rejected
  without clamping; reached/crossed goals require review without rewriting them.
- Eight targeted tests passed for gain/loss/maintenance arithmetic, malformed
  requests, caps/floor/BMI boundaries, stable goal snapshots, missing/forged and
  ineligible inputs, precision, immutable preview status, and offline execution.
- Service increment committed as b76ecfa. Added POST /api/calorie-preview with
  exact-Origin/session guards, strict one-field input, 2048-byte JSON cap, seven
  allowlisted output fields, and one joined owner-scoped profile/preference/goal
  snapshot. No target or plan is written and no default adjustment is inferred.
- Five targeted API checks and isolated migration round trips passed, including
  two-owner isolation, identity/result injection, revoked access, no input mutation,
  strict/ambiguous/oversized JSON, scope changes, and current weight vs goal baseline.
- API increment committed as 589bb99. Full isolated suite passed 171 tests, none
  skipped, with migration round trips and owned-cluster cleanup. pip check and
  offline catalogs passed. No schema/dependency/UI changes or configured database
  access occurred; no browser check/advisory audit was repeated.
- Started the capped canonical loopback server on port 8000. Live login returned
  200; preview without Origin returned 403 and same-Origin anonymous preview 401,
  all with no-store and no Server header. No private records were read/written.
- Next: explanatory preview UI, then separately reviewed proposal persistence and
  transactional approval/versioning. No calorie target or plan was activated.

## Next Work — Not Yet Completed

The reference catalog seed milestone is complete. Continue the original
profile → weekly plan → daily logging → weekly review → approved revision flow:

1. Review exercise prescription rules and user limitations before turning
   equipment candidates into workouts. Upstream source levels are not suitability
   approval. The calorie target approval milestone is complete; a calorie target
   does not create a weekly plan. See docs/calorie-approval.md.
2. Obtain separately identified product ingredient/diet/allergen evidence before
   automatic food selection. The current four composition-source reviews found
   insufficient evidence; do not repeat generic nutrient retrieval as if it
   supplies product composition. All four seeds remain nutrition-only and blocked.
   Unknown/ambiguous allergy names remain unresolved.
3. Review deterministic plan calculation inputs and safe failure states before
   connecting nutrition and exercise candidates into a weekly plan.
4. Build deterministic plan rules after inputs/catalogs are sufficient; then add
   owner-scoped persistence, guarded API, and UI in separate verified commits.

Later work remains: catalog expansion/composition review; verified calculation methods;
deterministic plans; daily logs; weekly review and approved plan versions;
TinyLlama/tokenizer integration; licensed datasets; LoRA/SFT and evaluation;
OpenCV plus a separately reviewed pose model; complete fitness-flow verification.
No model weights, AI inference, training, camera tracking, or workout/nutrition
plans are implemented or verified yet. Explicitly approved daily calorie target
versions use the existing experimental calorie preview policy.

## End-of-Day Handoff — 2026-10-30

- Re-read all 11 current project Markdown files and reconciled this record with
  the clean develop branch and recent commits. No application code changed.
- The goal milestone and selected 8–128-character password policy are complete.
  There is no pending password decision or local password-rule edit.
- The latest application baseline remains the 68 passing isolated checks recorded
  above; application tests and the dependency audit were not rerun for this
  documentation-only handoff.
- Next planned continuation: 2026-10-31 (Asia/Seoul), when the user resumes work.
  First read every project-owned Markdown file, including any newly added files;
  then inspect user changes, branch state, and runtime availability.
- At this handoff, the first next implementation increment was plain Python training-preference
  validation. Persistence, API, and UI follow as separate verified commits.
  Do not start those features as part of this handoff.
- This file preserves the project checkpoint for the next session. No automatic
  task or scheduled continuation has been created.

## Resume Checklist

- Read every project-owned Markdown file before code changes.
- Inspect git status, current branch, recent commits, and any user changes.
- Check runtime/database availability without exposing secrets or recreating data.
- Preserve the last verified baseline and select one small next increment.
- Implement, verify, update this record, and commit that increment separately.

## Calorie target approval and version history — 2026-11-06

- Read all 18 project-owned Markdown files before implementation. Started from
  clean synchronized `develop` at ae1d787. Recorded the approval boundary in
  `docs/calorie-approval.md` (738c596).
- Migration 0008 adds proposal approval lifecycle and constrained target version
  storage, including one active version per owner (c567eef). Proposal creation
  snapshots the current active version for stale-approval detection (93efe69).
- Transactional service locks owner inputs, revalidates source snapshots and
  recalculates the preview, supersedes the old version, and supports idempotent
  retries (bb9a8b5). The API requires strict exact-true confirmation and owner
  guards (08734ef); version history is bounded and private (1dbc3a4).
- The private proposal detail now offers explicit approval only while pending;
  approved and superseded versions appear truthfully in the detail, list, and
  target history pages (655ca7c). It creates a daily experimental calorie target,
  not a workout, meal, or weekly plan. OAuth remains deferred.
- Full disposable PostgreSQL regression passed 196 tests, none skipped, with
  downgrade/upgrade round trips. The configured database was checked at 0007
  without a target table and explicitly upgraded to 0008. Schema metadata only
  was inspected; no real user records or secrets were read or written.
- An isolated browser visit confirmed anonymous `/calorie-targets` redirects to
  login. The temporary tab, server, and test cluster were removed. Manual signed-in
  browser approval remains a verification gap; automated owner/page/API tests pass.
- `pip check` and offline catalog verification passed. The updated bounded
  loopback server was started on port 8000; live anonymous checks returned 303
  for the target page and 401 for both target read APIs, with `no-store` and
  no `Server` response header.
- Next: review exercise rules and limitations, then independently review missing
  food composition evidence before any automatic plan selection. Do not claim
  the approved calorie target is a full plan or clinical recommendation.
