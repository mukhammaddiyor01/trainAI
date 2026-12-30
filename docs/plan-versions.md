# Weekly Plan Versions

The plain approval service decides whether a validated weekly plan proposal
can become a version. It returns the next version number or the ID of the
version created by an earlier approval. It performs no writes.

## Approval rules

- Approval requires an explicit boolean confirmation.
- A pending proposal records its base version, the digest of its source inputs,
  and the digest of its validated plan content. The current source digest and
  active version must match the proposal before a new version can be created.
- The first version is numbered 1. Each replacement uses the active version's
  number plus 1. The previous version remains in history.
- Retrying an approved proposal returns its original version, including after
  that version has been superseded. An inconsistent or foreign version fails.

## Persistence boundary

The future storage transaction must resolve ownership from the session, lock
the owner's profile and current plan, and recompute the source digest from
current validated inputs and policy versions. It must verify the stored plan
content against its digest and revalidate the content before calling the
approval service. These digests are computed by the server from a defined
canonical representation. Browser supplied digests cannot establish trust.

The transaction must create the version and mark the proposal approved
atomically, with unique owner/version and proposal constraints and a partial
unique index for one active version per owner. A superseded version remains
readable. Concurrent approvals must use the same lock order. No plan may be
deactivated without a replacement under the current numbering contract.

The service currently has no storage or API. Exercise suitability, dosage,
food composition, and allergy checks still require reviewed evidence before
weekly plan content can be generated or approved.

## Source snapshot

`plan_source_snapshot` validates the current profile, goal, training and food
preferences, energy choices, movement report, optional capability reports,
and catalog records. It requires an active calorie target belonging to the
same owner. The target's saved calculation inputs and recomputed preview
must match the current inputs and policy versions.

The service hashes a canonical JSON representation of the validated values,
owner, target reference, catalog records, exercise review results, and food
review results. Catalogs are ordered by ID and preference selections use their
normalized order. The format identifier is `weekly-plan-sources-v1`. Changes
to any included source invalidate a pending proposal. The server must load
the inputs from owner-scoped storage and compute the digest locally. The digest
does not establish that a plan is eligible for approval.

The plan content validator must still verify exact exercise doses, recovery,
food composition, dietary restrictions, portions, and schedule constraints.
The current catalog blocks automatic selection. A future change to snapshot
semantics must introduce a new format version.

## Weekly content review

`review_weekly_plan_content` accepts an explicit seven-day draft. It checks
the two strength days against saved availability and recovery spacing,
requires one meal at each saved local time, and validates catalog IDs and
portion bounds. Exercise sets, repetitions or hold seconds, rest, and recovery
must use supported values. The minimum known duration must fit the session;
movement time for repetitions and transitions are not included in that bound.

For each workout day the review reports available seconds, known seconds from
holds and between-set rests, and whether repetitions remain untimed. The
difference is time remaining after known work. It does not measure transitions,
warm-up, or other activity, even when all exercises use timed holds.

The review reports selection blockers and daily nutrient totals, preserving
unknown values. It compares a proposed dose with the exact reviewed candidate
where one exists. The current catalog still has unresolved selection blockers.
The normalized draft receives a digest using `weekly-plan-content-v1`.

The review also totals explicit portions into a weekly shopping list by exact
food ID and preparation state. Raw and cooked records stay separate. Quantities
are grams from the draft, with no yield conversion or package size estimate.
The list inherits the draft's selection blockers and remains a draft output.

Approval also requires a reviewed policy for session duration and nutritional
target alignment, plus resolution of exercise and food selection blockers.
Those policies and the persistence transaction remain future work. The review
does not establish a complete or suitable prescription.

## Proposal readiness

`review_plan_readiness` validates the source snapshot and reviews the draft
against those same inputs. It returns the source and content digests, daily
planned energy differences from the active target, and the selection issues.
The review also returns the draft shopping items and per-workout-day timing bounds. The weekly energy
comparison reports the sum of the daily targets and the number of days with
known planned energy. When all seven days are known it reports the planned sum,
signed difference, and mean absolute daily difference. The latter preserves
variation when positive and negative differences cancel in the weekly sum.
If any day is unknown, all planned weekly comparisons remain unknown.
Missing nutrient values remain unknown. A stale calorie target raises an error.

These comparisons describe draft arithmetic. They do not establish a tolerance
or nutritional adequacy. The existing daily target is an estimate, as described
in [energy estimation](energy-estimation.md). The
[Health Canada reference](https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables.html)
defines estimated energy requirements as predicted average intake for energy
balance in a defined group. It does not establish an acceptance threshold for
this draft review.

The current review reports `session_duration_policy_unreviewed` and
`nutrition_target_policy_unreviewed`. Full session timing and an acceptable
energy difference have no reviewed policy yet. The resulting review cannot
authorize a proposal until these policies and catalog selection issues are
resolved. The future transaction must recompute the review from current data.

## Comparing plan revisions

`compare_plan_content` compares two server supplied, normalized weekly content
reviews. It returns changed weekdays with exercise additions, removals and
changes, changes to the relative order of shared exercises, and before and
after meals keyed by local time. A moved meal appears as a removal and an
addition. Identical content produces an empty result.

The comparison describes draft content only. It does not establish readiness,
explain why a change is appropriate, or approve a version. A future approval
flow must retain the reviewed reason for each proposed change and recheck the
current source and content digests.

## Revision explanations

`explain_plan_revision` requires a pending proposal, its active base version,
both matching content reviews, and one explicit explanation for each changed
exercise, exercise order, or meal. The server derives the change keys from the
comparison. Explanations are printable text of at most 240 characters.

The result binds normalized reasons to the owner, proposal, base version,
source digest, and both content digests in a deterministic fingerprint.
Reasons describe the supplied rationale. The service does not verify the
rationale's factual accuracy or approve the proposal. Initial plans have no
base revision and use a separate creation flow. Persistence and approval must
recheck the bindings and the current readiness review.

## Revision approval decision

`decide_revision_approval` requires explicit confirmation. For a pending revision
it checks the current server readiness review against the owner, source and
content digests, the active base version, and the recomputed explanation
fingerprint. A blocked review prevents approval. An approved retry returns the
original version through the existing version decision rules.

The caller must load and recompute these values on the server inside the
storage transaction. This service returns a decision and performs no writes.
The current catalog and policy blockers still prevent live approval.

## Storage schema

Migration 0017 defines weekly proposal and version tables. Owner scoped foreign
keys link a revision to its base and an approved version to its proposal.
The schema preserves content snapshots, digests and explanations, with one
active version per owner.

## Transactional storage

`create_weekly_plan_proposal` locks the owner's profile, loads saved inputs and
the active calorie target, and reviews the draft before saving a pending
proposal. Revisions bind explicit reasons to the active base. Initial plans
have no revision reasons.

`approve_weekly_plan_proposal` requires confirmation and locks the same profile.
It verifies the stored content digest, reloads current inputs, recomputes
readiness, and checks the base version and explanations. It supersedes the
previous version and creates the new version in one transaction. An approved
retry returns the original version. Profile and preference writers share the
profile lock so input changes serialize with approval.

Historical content is decoded against its stored digest for comparison.
Current suitability is evaluated for the proposed content using current inputs.
The existing catalog and policy blockers prevent real proposal creation and
approval. The service has no HTTP endpoint yet.

## Private API

All routes under `/api/weekly-plans` require the signed-in account and reject
query parameters. The owner is taken from the session.

- `POST /proposals` accepts seven explicit days and a list of reasons.
  Initial plans use an empty reasons list. The JSON body is limited to 65536
  bytes. Each day accepts up to 20 exercises and eight meals, each with up to
  50 portions. The service reviews the draft against current saved inputs.
- `GET /proposals/{id}` returns proposal metadata.
  `GET /proposals/{id}/days/{weekday}` returns one day and its reasons.
- `POST /proposals/{id}/approve` requires `{"confirm":true}` in at most
  2048 bytes. It rechecks the proposal and returns the resulting version.
- `GET /versions` returns the latest 20 version summaries.
  `GET /versions/active` and `GET /versions/{id}` return version metadata.
  `GET /versions/{id}/days/{weekday}` returns one day of a version.

Writes require the exact Origin. Weekdays use Monday 1 through Sunday 7.
A missing or foreign record returns 404. A draft blocked by current catalog
or readiness rules returns 409. Invalid input returns 422. Current catalog
blockers prevent live proposal creation. No plan is generated automatically.

## Private review pages

Open `/weekly-plan` from the account page to see the latest 20 proposals
and versions. Detail pages at `/weekly-plan/proposals/{id}` and
`/weekly-plan/versions/{id}` display saved days for the signed-in owner.
Responses are not cached. Missing and foreign records return the same 404.

A pending proposal requires an explicit checkbox confirmation before the
browser calls the existing approval endpoint. Approval rechecks readiness
and the active version. A successful response opens the approved version.
The page does not generate drafts. Catalog blockers still apply.

## Draft review without persistence

`POST /api/weekly-plans/draft-review` accepts a strict object containing
seven explicit days. It uses the same 65536-byte limit, session owner and
exact Origin guard as proposal creation. It reads the current inputs under
the profile lock and runs the existing readiness review without saving a
proposal or changing a version.

The response contains readiness, issue counts grouped by code, and seven
daily energy comparisons. Unknown energy values remain null. Missing saved
inputs return 409 and invalid drafts return 422. The response does not expose
source digests or private input snapshots. A successful review does not
authorize approval or guarantee that later inputs remain unchanged.

## Manual draft editor

Open `/weekly-plan/draft` from weekly plans while signed in. Enter exercises,
sets, repetitions or hold seconds, rest, meal times and food portions for
each weekday. The editor uses the bundled catalog and sends the explicit
schedule to the draft-review endpoint. Match saved availability and meal times.
The editor does not save drafts or create proposals. Results are cleared when
the inputs change. Current catalog and policy blockers still apply.

## Session capacity comparison

Draft review returns a timing comparison for each training day. Known seconds
include static holds and between-set rest. Repetition and transition durations
are not estimated. If known work leaves no time for untimed repetitions, the
review reports a session capacity issue. A known-work fit does not establish
that the complete session fits. The existing duration-policy blocker remains
until a complete policy is reviewed.

## Weekly energy comparison

Draft review reports the weekly target, planned total, net difference and mean
absolute daily difference. Opposing daily differences can cancel in the net
total. When any day has unknown energy, weekly planned totals and differences
remain unknown. No acceptable deviation threshold is implied.

## Weekly macronutrient coverage

Draft review totals protein, fat and carbohydrate grams independently. A
nutrient's weekly total is available only when all seven days are known.
Zero is a known value. These totals do not determine nutritional adequacy or
personal targets. The [NIDDK Body Weight Planner](https://www.niddk.nih.gov/health-information/weight-management/body-weight-planner)
describes a separate personalized calorie planning tool and its scope.

## Weekly food quantities

Draft review exposes the existing shopping totals by food ID and preparation
state. The editor shows the combined grams across the seven entered days.
Raw and cooked records remain separate. Quantities reflect the draft and do
not establish food suitability.

## Revision preview

The draft editor can load the owner's active version into the form.
Draft review compares normalized content with the active version and returns
its ID and the change keys requiring explanations. An initial draft has no
base version. An unchanged draft has no required keys. The proposal
transaction still checks the active version and the explanations when saving.

## Revision explanations and saving

The editor asks for one explanation per change key. When a draft passes
readiness, the user can save it as a pending proposal. The request includes
the reviewed base version ID, or null for an initial plan. The transaction
checks that base against the current active version. A changed base requires
another review. Approval remains a separate action.

API clients may include `expected_base_version_id` to request the same
concurrency check. Omitting the field retains the existing API behavior.

## Change summaries

Draft review includes summaries for up to 50 changes, alongside the complete
list of explanation keys. Exercise summaries show sets, duration or reps,
and rest. Meal summaries show portion counts and total grams. Exercise order
summaries show the relative order of shared exercises. Long order summaries
are limited to 150 characters. The response indicates when details are truncated.
