# Exercise Selection Readiness

Reviewed 2026-11-08. This boundary records why a sourced exercise can or cannot
enter a future workout selector. It does not prescribe a movement, establish
medical clearance, or generate a workout.

## Evidence and decision

The [U.S. Physical Activity Guidelines, second edition](https://odphp.health.gov/sites/default/files/2019-09/Physical_Activity_Guidelines_2nd_edition.pdf)
describe muscle-strengthening activity and gradual progression. Their population
guidance does not validate the technique, load, repetitions, or individual
suitability of any TrainAI catalog ID. [CDC guidance](https://www.cdc.gov/physical-activity-basics/guidelines/chronic-health-conditions-and-disabilities.html)
advises people with chronic conditions or disabilities to discuss appropriate
activity types and amounts with a qualified professional. A self-reported
limitation needing adaptation therefore needs a separate review path.

The bundled exercise records have reviewed provenance and equipment only.
Their upstream `source_level` is not an eligibility verdict. Every current record
remains blocked from automatic selection until an exercise-specific suitability
and dosage review supplies supported sets, repetitions or hold duration, rest,
recovery, and alternatives. This is an unresolved product requirement, not a
claim that the exercise itself is unsafe.

## Bodyweight squat source-mapping review — 2026-11-08

The [ACSM 2026 resistance-training update](https://acsm.org/resistance-training-guidelines-update-2026/)
summarizes evidence for healthy adults, supports bodyweight training, and emphasizes
individual goals and safety. It does not identify a TrainAI catalog exercise or
provide a complete prescription for its technique, rest, adaptation, and fallback.

The [NHS strength-exercise page](https://www.nhs.uk/live-well/exercise/strength-exercises/)
describes a chair-supported mini-squat with a comfortable partial bend and five
repetitions. The retained `Bodyweight_Squat` source record instead describes a
body-only squat with no chair, a different stance, and full depth when possible.
Those are distinct movement variants. Transferring the NHS mini-squat's five reps
or implied support to the current catalog ID would misstate the exercise and its
equipment requirement. The [NHS squat video page](https://www.nhs.uk/live-well/exercise/strength-and-flex-exercise-plan-how-to-videos/)
also gives general suitability cautions, not an individual clearance decision.

Decision: `exercise-bodyweight-squat` remains unreviewed for automatic selection.
No dose, rest period, adaptation, or alternative has been authored from these
sources. The other catalog records retain the same blocker. A future supported
mini-squat would require its own exact catalog identity and equipment review.

## Exact catalog review — 2026-11-14

The source revision and source IDs below refer to the six pinned local metadata
records, not interchangeable exercise names. This review identifies missing
prescription evidence; it does not assign sets, repetitions, load, rest, or a
personal suitability verdict.

| Catalog ID | Retained movement | Exact-variant finding | Prescription review still needed |
| --- | --- | --- | --- |
| `exercise-bodyweight-squat` | Unsupported bodyweight squat, full depth when possible | The [NHS chair-supported mini-squat](https://www.nhs.uk/live-well/exercise/strength-exercises/) is a different variant. | Suitability, dose, rest/recovery, and a supported alternative. |
| `exercise-pushups` | Floor push-up from toes, with hands about 36 inches apart | The [NHS wall press-up](https://www.nhs.uk/live-well/exercise/strength-exercises/) differs in support and angle. The [ACE floor push-up](https://www.acefitness.org/resources/everyone/exercise-library/41/push-up/) uses a shoulder-width hand position, so its technique is not an exact match either. | Suitability, dose, rest/recovery, and a supported alternative for the retained variant. |
| `exercise-plank` | Forearm-and-toe hold | The retained source says to hold as long as possible; this is not a bounded duration for a personalized plan. | Suitability, bounded hold duration, rest/recovery, and a supported alternative. |
| `exercise-dumbbell-bench-press` | Dumbbells on a flat bench | Equipment provenance does not supply a safe starting load or set structure. | Suitability, load and dose, rest/recovery, and a supported alternative. |
| `exercise-one-arm-dumbbell-row` | One dumbbell with flat-bench support | Equipment provenance does not supply a safe starting load or set structure. | Suitability, load and dose, rest/recovery, and a supported alternative. |
| `exercise-pullups` | Bar-supported pull-up | A bar requirement does not establish whether a user can perform a repetition or what adaptation is appropriate. | Suitability, dose, rest/recovery, and a supported alternative. |

The [ACSM 2026 update](https://acsm.org/resistance-training-guidelines-update-2026/)
and [NHS general strength guidance](https://www.nhs.uk/live-well/exercise/how-to-improve-strength-flexibility/)
describe population-level training and gradual progression. Their general
set/repetition ranges cannot fill the exact movement, user, rest, and alternative
gaps above. The next implementation step is an explicit per-ID review gate tied
to the pinned source identity. All six records in this review stay ineligible for automatic
selection until each required field has supported evidence and a tested rule.

## Bodyweight squat alternative and dose review — 2026-12-06

The [NHS strength-exercise guidance](https://www.nhs.uk/live-well/exercise/strength-exercises/)
describes both chair-supported mini-squats and sit-to-stand. It advises five
repetitions for each example, gradual increases, and doing the page's exercises
at least twice a week. The mini-squat uses a chair for balance and a comfortable
partial bend; sit-to-stand starts from a chair. Neither matches the retained
`Bodyweight_Squat` record, which is unsupported and asks the user to descend to
full depth if able. The five repetitions therefore cannot be assigned to that
catalog ID, and the page does not give a between-set rest interval.

The [ACSM 2026 resistance-training summary](https://acsm.org/resistance-training-guidelines-update-2026/)
supports bodyweight exercise for healthy adults and says training should be
matched to individual goals. Its general recommendations do not establish an
exact dose, rest interval, recovery schedule, or suitability rule for this
catalog movement. The NHS alternatives may inform a separate supported-movement
review, but this review did not verify an exact, reusable source record and
catalog identity for adding one as TrainAI's alternative.

Decision: keep `exercise-bodyweight-squat` blocked from automatic selection.
Do not transfer the chair-supported example's repetitions or equipment to the
unsupported squat, and do not create a new alternative ID from a variant name
alone. Suitability, exact-ID alternative, dose, and rest/recovery remain open.

## Push-up alternative and dose review — 2026-12-06

The retained `Pushups` record is a floor push-up from the toes with hands about
36 inches apart. The [NHS wall press-up](https://www.nhs.uk/live-well/exercise/strength-exercises/)
uses a wall and a more upright body angle; it suggests three sets of five to ten
repetitions. This is a distinct supported variation, and that page does not state
a reuse license for adopting its instructions as a TrainAI catalog record.

The [ACE push-up library](https://www.acefitness.org/resources/everyone/exercise-library/41/push-up/)
describes a floor push-up with shoulder-width hands and labels it intermediate,
so its hand position does not match the retained wide-hand record. An [ACE
professional article on push-up progressions](https://www.acefitness.org/resources/pros/expert-articles/7265/perfecting-the-push-up-for-all-levels/)
describes knee push-ups as a reduced-lever alternative and gives two sets of six
to eight repetitions with one minute rest as an initial client progression. It
does not establish suitability or recovery for TrainAI users, and the article
does not provide a reusable catalog-data license. The pinned six-record
Free Exercise DB snapshot contains no knee-push-up alternative ID.

The [NHS general strength guidance](https://www.nhs.uk/live-well/exercise/how-to-improve-strength-flexibility/)
gives population-level repetition and set ranges, while the [ACSM 2026
recommendations](https://acsm.org/resistance-training-guidelines-update-2026/)
emphasize individual goals and safety. Neither resolves exact-variant suitability
or between-set rest/recovery for the retained wide-hand push-up.

Decision: keep `exercise-pushups` blocked from automatic selection. Treat the
wall and knee versions as research candidates only; do not create an alternative
ID without a retained source with verified reuse terms and a reviewed exercise
identity. Suitability, exact-ID alternative, dose, and rest/recovery remain open.

## Dumbbell bench press load and alternative review — 2026-12-06

The retained `Dumbbell_Bench_Press` record requires a flat bench and two
dumbbells. The [ACE Chest Press library](https://www.acefitness.org/resources/everyone/exercise-library/19/chest-press/)
describes a closely matching flat-bench dumbbell press, controlled lowering,
and spotter-assisted setup. ACE labels it **intermediate**, while the retained
Free Exercise DB record is labeled **beginner**. These labels do not determine
an individual user's ability, and the difference prevents treating the ACE
entry as a direct suitability confirmation. The ACE page does not prescribe a
starting dumbbell load or sets/repetitions.

The [NHS general strength guidance](https://www.nhs.uk/live-well/exercise/how-to-improve-strength-flexibility/)
offers population-level repetition and set ranges and gradual progression. The
[ACSM 2026 resistance-training update](https://acsm.org/resistance-training-guidelines-update-2026/)
likewise says that load and volume depend on goals and safety; its heavier-load
example for strength is not a TrainAI starting load or a personalized dose.
Neither source resolves how to select a safe initial weight for this exact
catalog record or establishes its suitability and recovery needs.

No alternative with an exact retained catalog ID and independently reviewed
reuse terms was identified in this review. A floor press changes the support
surface and range; a push-up is also a separate movement and remains blocked by
its own review. Do not use either as an implicit substitution.

Decision: keep `exercise-dumbbell-bench-press` blocked from automatic
selection. Starting load, dose, rest/recovery, suitability, and an exact-ID
alternative remain open.

## One-arm dumbbell row alternative and dose review — 2026-12-07

The retained `One-Arm_Dumbbell_Row` uses one hand and the same-side leg on a
flat bench, with the opposite hand holding a dumbbell. The [ACE Single-arm Row
library](https://www.acefitness.org/resources/everyone/exercise-library/126/single-arm-row/)
describes a close bench-supported dumbbell row, but uses the opposite knee and
hand as supports and labels the exercise **intermediate**. The retained Free
Exercise DB record is labeled **beginner**. Neither source label determines
individual suitability, and the support-position difference means the ACE
description is not a verbatim identity match. ACE supplies technique cues but
no starting load or exercise-specific set/repetition prescription on that page.

The [NHS general strength guidance](https://www.nhs.uk/live-well/exercise/how-to-improve-strength-flexibility/)
offers a population-level range of eight to twelve repetitions per set, two to
three sets, and gradual progression across major muscle groups. It does not
define a load, rest interval, or recovery schedule for this exact supported row.
The [ACSM 2026 update](https://acsm.org/resistance-training-guidelines-update-2026/)
likewise emphasizes matching load and volume to individual goals and safety;
its strength example does not establish a beginner starting weight or a
personalized TrainAI prescription.

ACE also lists seated-row variations using bands/cables or a weight machine.
Those require different equipment and have no exact ID in TrainAI's pinned
six-record catalog. They are not substitutes for this bench-supported row.

Decision: keep `exercise-one-arm-dumbbell-row` blocked from automatic
selection. Do not assign the broad NHS range as its dose or infer a dumbbell
load from equipment access or the source-level label. Suitability, exact-ID
alternative, load/dose, and rest/recovery remain open.

## Pull-up ability, alternative, and dose review — 2026-12-07

The retained `Pullups` source describes an overhand bar hang, a selected grip
width, and pulling until the upper chest reaches the bar. The [ACE exercise
library](https://www.acefitness.org/resources/everyone/exercise-library/equipment/pull-up-bar/)
classifies pull-ups as intermediate, while the pinned Free Exercise DB record
labels them beginner. These source levels are inconsistent and neither tells us
whether an individual can safely complete a controlled repetition. The catalog
record also needs a pull-up bar even though its upstream equipment label says
body only; TrainAI's reviewed equipment metadata already adds that requirement.

An [ACE professional chin-up article](https://www.acefitness.org/continuing-education/certified/february-2025/8800/the-ace-do-it-better-series-chin-ups/)
describes band assistance to reduce the bodyweight lifted, but it is a chin-up
progression with a different grip, not an exact overhand pull-up record. The
band-assisted method still uses a bar and has no matching ID in TrainAI's pinned
six-record catalog. Its client examples do not establish a reusable catalog-data
license or one suitable starting assistance level for TrainAI users.

The [NHS general strength guidance](https://www.nhs.uk/live-well/exercise/how-to-improve-strength-flexibility/)
and [ACSM 2026 recommendations](https://acsm.org/resistance-training-guidelines-update-2026/)
provide population-level strength guidance, but not a starting assistance/load,
rep target, rest interval, or suitability rule for this exact pull-up. The
current saved movement-limitation answer does not establish pull-up capacity.

Decision: keep `exercise-pullups` blocked from automatic selection. Do not
interpret the source-level label or equipment access as evidence of ability, and
do not reuse a chin-up ID for an overhand pull-up. A functional suitability rule,
source-matched alternative with verified reuse terms, dose, and rest/recovery
remain open.

## Pinned alternative record screen — 2026-12-08

Screened the full pinned [Free Exercise DB revision](https://github.com/yuhonas/free-exercise-db/tree/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5)
for distinct source records that might support the current blocked movements.
The pinned [license](https://github.com/yuhonas/free-exercise-db/blob/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5/LICENSE.md)
is Unlicense. This establishes reuse terms for the dataset, but not exercise
suitability, dose, or permission for the project's own material.

| Current movement | Exact source record | Screen result |
| --- | --- | --- |
| `exercise-pullups` | [`Band_Assisted_Pull-Up`](https://github.com/yuhonas/free-exercise-db/blob/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5/exercises/Band_Assisted_Pull-Up.json) | Added as the separate `exercise-assisted-pullups` catalog candidate. It uses a bar and band; its instructions place one bent knee in the band. Source `force: null` and `equipment: other` are preserved in retained evidence; required equipment is explicitly mapped to `pull_up_bar` and `resistance_bands`. The beginner label does not establish user ability or assistance level. |
| `exercise-pushups` | [`Incline_Push-Up_Wide`](https://github.com/yuhonas/free-exercise-db/blob/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5/exercises/Incline_Push-Up_Wide.json) | Beginner, chest-primary, and wide-hand, but it uses a Smith-machine bar or stable elevated platform. This is a separate raised-support variation; equipment mapping and a suitability/dose review are still required. |
| `exercise-one-arm-dumbbell-row` | [`Dumbbell_Incline_Row`](https://github.com/yuhonas/free-exercise-db/blob/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5/exercises/Dumbbell_Incline_Row.json) | Beginner and middle-back-primary, but it rows two dumbbells while leaning into an incline bench. It is not the retained one-arm flat-bench technique; bench/dumbbell mapping and separate suitability/dose review remain open. |
| `exercise-dumbbell-bench-press` | [`Dumbbell_Bench_Press_with_Neutral_Grip`](https://github.com/yuhonas/free-exercise-db/blob/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5/exercises/Dumbbell_Bench_Press_with_Neutral_Grip.json) | Beginner, chest-primary, flat-bench dumbbell press with palms facing each other. It is a grip variant, not evidence of pain relief, easier execution, or individual suitability; load and dose still need review. |
| `exercise-bodyweight-squat` | [`Chair_Squat`](https://github.com/yuhonas/free-exercise-db/blob/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5/exercises/Chair_Squat.json); [`Box_Squat`](https://github.com/yuhonas/free-exercise-db/blob/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5/exercises/Box_Squat.json) | Excluded as misleading alternatives: Chair Squat describes a Smith-machine bar squat, and Box Squat is an intermediate barbell movement using a rack and box. Neither is the retained bodyweight squat or a clearly supported bodyweight progression. |
| `exercise-plank` | No exact forearm-and-knee record identified in targeted name/instruction searches. | Keep the separate knee-supported plank alternative unresolved; do not reuse the toe-supported plank identity. |

The assisted pull-up is retained as a source-backed equipment candidate, not as
an approved prescription. Its exact identity is recorded in
`backend/services/exercise_prescriptions.py`, where it keeps explicit
suitability, dose, rest/recovery, and alternative gaps. The generic selector
continues to fail closed on those gaps. A user's saved pull-up-bar access and
beginner experience do not establish the ability to complete an assisted
repetition or choose a band strength. All source records are linked at the same
pinned revision; no images were copied. Keep selector eligibility blocked.

## Band-assisted pull-up suitability and dose evidence — 2026-12-10

The pinned [`Band_Assisted_Pull-Up` source record](https://github.com/yuhonas/free-exercise-db/blob/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5/exercises/Band_Assisted_Pull-Up.json)
describes assistance from a band looped around a pull-up bar and placed under
one bent knee. It does not specify a band resistance, repetition/set target, rest,
weekly frequency, or user-readiness rule.

The [NASM exercise-library entry](https://www.nasm.org/resource-center/exercise-library/band-assisted-pull-up)
labels its band-assisted pull-up **intermediate** and says its training examples
should be adjusted to band strength and individual capability. It describes the
band under the feet or knees, controlled ascent and descent, and warns against
excessive assistance and momentum. It offers 3–5 sets of 5–10 repetitions, but
gives no inter-set rest or weekly recovery interval. That range is an external
example, not TrainAI's prescription: it is not reconciled with the pinned source's
beginner label, does not identify a measurable assistance level, and does not
establish a user's ability. Its alternate foot placement also must not silently
change the pinned catalog technique, which specifies the band under one bent knee.

The [2026 ACSM resistance-training position stand](https://doi.org/10.1249/MSS.0000000000003897)
and its [official summary](https://acsm.org/resistance-training-guidelines-update-2026/)
emphasize individual goals and safety for healthy adults. Its strength example
uses 2–3 sets at loads of at least 80% 1RM; that load measure cannot be mapped to
an unmeasured elastic-band assistance level. Its evidence summary does not supply
a single required inter-set rest interval for this exercise. The [NHS general
strength guidance](https://www.nhs.uk/live-well/exercise/how-to-improve-strength-flexibility/)
offers a broad 8–12-repetition range and gradual progression, not a band-assisted
pull-up-specific readiness, assistance, or recovery rule.

A self-report may record only capability the user already knows from prior
experience, such as whether they have completed a controlled band-assisted
repetition with the pinned knee-under-band setup. It must not tell a user to test
the movement, turn the answer into medical clearance, choose band resistance, or
substitute for review of pain, adaptation needs, setup, and other safety limits.
The current `none_reported` movement-limitation answer and saved `beginner`
experience do not clear any of those gaps. A prior controlled repetition is
historical familiarity only; it does not establish present suitability or a safe
band and dose.

Decision: do not adopt the NASM or general NHS ranges as an automatic dose, and
do not infer a rest/recovery interval from general training frequency guidance.
Keep `exercise-assisted-pullups` blocked. Suitability input, appropriate
assistance, a bounded dose, inter-set rest, recovery, and an exact-ID alternative
remain unresolved.

The NASM technique details improve source comparison but do not close these
TrainAI-specific gates or authorize automatic selection.

## Band-assisted pull-up training-study scope — 2026-12-10

The [Springfield College thesis by Cormier (2018)](https://cdm16122.contentdm.oclc.org/digital/api/collection/p16122coll1/id/260672/download#page=3)
reports a four-week band-assisted protocol for 22 Division III female student
athletes aged 18–24. Participants were moderately trained, medically cleared for
sport, familiarized with the movement, and trained under a Certified Strength
and Conditioning Specialist. Participants performing more than two pull-ups at
baseline were excluded. The study attached the band to the bar and placed it
under the foot, which differs from the pinned catalog record's bent-knee setup.

The study used two sessions per week, 48–96 hours apart. Its first and second
weekly sessions used 3×4 and 4×8 repetitions, respectively, with the band
adjusted to complete the prescribed repetitions and reduced when all repetitions
were completed at the required cadence. The method does not specify rest between
sets. After four weeks, neither training protocol significantly improved the
maximum-repetition pull-up test. These values describe one supervised athletic
study protocol; they are not a general-adult recommendation or a TrainAI dose.

The thesis states copyright © 2018 Andrew S. Cormier and provides no reuse
license. Keep it as a linked research reference only; do not copy its exercise
content into TrainAI's catalog. Its population, supervision, different band
placement, missing inter-set rest, and copyright status mean it cannot close the
identity, rights, assistance, suitability, dose, or recovery gates. Keep
`exercise-assisted-pullups` blocked.

## Pull-up alternative exact-ID screen — 2026-12-10

The pinned Free Exercise DB revision contains several related pulling records.
Their [Unlicense provenance](catalogs.md#exercise-source-and-rights)
allows the project to retain their source metadata, but does not establish that
they are suitable alternatives for a particular user or provide a prescription.

| Exact source record | Technique and equipment evidence | Alternative decision |
| --- | --- | --- |
| [`Chin-Up`](https://github.com/yuhonas/free-exercise-db/blob/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5/exercises/Chin-Up.json) | Source level beginner, `force: pull`, and `equipment: null`; instructions explicitly require a pull-up bar, narrow grip, palms toward the torso, and a bodyweight hang. | Related vertical-pull variation with a mappable `pull_up_bar` requirement, but not shown to reduce load or help someone unable to perform a pull-up. Do not use it as an automatic fallback or infer suitability from its source level. |
| [`Inverted_Row`](https://github.com/yuhonas/free-exercise-db/blob/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5/exercises/Inverted_Row.json) | Source level beginner, `force: pull`, and `equipment: null`; instructions require a waist-height rack bar or Smith machine and describe a horizontal row with heels on the floor. | Different movement plane and setup. The current preference choices do not distinguish a rack bar from a Smith machine, so an exact equipment filter cannot be represented. Do not map it to `pull_up_bar` or a generic barbell choice. |
| [`Wide-Grip_Lat_Pulldown`](https://github.com/yuhonas/free-exercise-db/blob/f00c92c7dcf1216a928a52c3706c7ce8e2f71ed5/exercises/Wide-Grip_Lat_Pulldown.json) | Source level beginner, `force: pull`, and `equipment: cable`; instructions require a seated pull-down machine, a high pulley with a wide bar, and a fitted knee pad. | A distinct vertical-pull candidate. The current `cable_machine` preference does not confirm the specific pull-down station, attachment, and knee pad, and no starting load, dose, rest, or suitability rule is reviewed. Keep it as a research candidate, not an approved fallback. |

Decision: none of these records clears the pull-up alternative gate today. The
chin-up retains a bodyweight hang, the inverted row has an unrepresentable exact
equipment setup, and the lat pulldown lacks equipment specificity and prescription
evidence. Do not add or select them as automatic substitutes. Keep
`exercise-pullups` and `exercise-assisted-pullups` blocked until an exact-ID
alternative and its own suitability and prescription rules are reviewed.

## Alternative relationship and equipment model boundary — 2026-12-11

The current catalog `required_equipment` field and equipment filter use an
all-required rule: a movement is returned only when the user has every listed
item. They do not model alternatives such as a rack bar **or** a Smith machine.
The saved training-preference vocabulary has seven broad values persisted as a
bit mask bounded to 0–127. Do not reinterpret `barbell`, `pull_up_bar`,
`cable_machine`, or `weight_machines` as a more specific station or support that
the user has not selected.

When a workout selector actually needs exercise alternatives, represent each
relationship with the exact pinned source revision, target exercise ID, and
alternative exercise ID. Represent equipment as groups where all items within a
group are required and any one complete group is sufficient. Keep that movement
relationship separate from suitability, ability, dose, and rest/recovery gates;
an alternative link alone must not make either exercise selectable. Keep these
relationships in the reviewed catalog/service boundary unless user-specific
alternative choices later require persistence.

Collect precise equipment capabilities in an authenticated plan request rather
than expanding onboarding. Ask only for requirements used by otherwise eligible
candidates, let availability vary by requested training day, reject unsupported
or contradictory equipment values, and exclude candidates whose complete
requirement group was not confirmed. Snapshot validated per-day equipment context
with the pending plan proposal and resulting immutable plan version. The existing
broad profile choices remain defaults/filters, not proof of an exact rack,
machine, attachment, or support.

Do not widen the current preference vocabulary or equipment mask for this
documentation stage. If a future selector needs the inverted row or lat pulldown,
add exact options for rack-bar, Smith-machine, and lat-pulldown-station access
only with an additive migration, append-only bit assignments, strict API/schema
and UI updates, and focused verification. Until then, the pinned records remain
research candidates and the current pull-up alternative blocker stays active.

## Prior-experience capability report boundary — 2026-12-09

The only capability fact currently suitable for collection is the user's report
of prior performance, not an assessment or a request to attempt the movement.
Use one required answer to this question:

> Based only on your experience before today, have you completed at least one
> controlled band-assisted pull-up using a pull-up bar and a band under your knee?

Allowed answers:

- `prior_controlled_rep_reported` — the user reports completing at least one
  controlled repetition with that setup before today.
- `no_prior_controlled_rep_reported` — the user reports no known controlled
  repetition with that setup. This does not predict what they can do later.
- `unsure` — the user cannot make either report.

The form must start with no selected answer and say to use prior experience only;
it must not instruct, encourage, or link the user to a physical test. The answer
is a self-report, not observed movement quality, proof of current ability, a
band-strength selection, a diagnosis, or medical clearance. Do not collect free
text, injuries, diagnoses, or guessed ability. The existing general
movement-limitation answer remains an independent gate.

The private `/assisted-pullup-capability` flow stores one owner-keyed row per
profile with no default or backfill. Its GET/PUT API uses the authenticated
owner, strict one-field validation, exact-Origin writes, a 2048-byte JSON bound,
and the existing response/rate limits. The private page is profile-first and
reloads only the saved owner's answer. Do not log or export it.

This answer must not alter `exercise_prescription_gaps` or clear any selector
blocker by itself. Even `prior_controlled_rep_reported` leaves exercise
suitability, assistance choice, dose, rest/recovery, and alternative review
unresolved. Keep the candidate unavailable to automatic workout selection.
The self-report is not connected to `plank_capability_blockers`,
`exercise_prescription_gaps`, or selector eligibility. It records only what the
owner reports having done before today; no movement is demonstrated or requested.

## Front-plank dose review — 2026-11-14

The retained `Plank` record describes a prone, straight-body hold supported by
forearms under the shoulders and toes. The [ACE Front Plank exercise library](https://www.acefitness.org/resources/everyone/exercise-library/32/front-plank/)
describes the same support points and alignment, with no equipment. Its difficulty
label is **intermediate**; the retained catalog's `source_level` says **beginner**.
Neither label alone proves suitability for an individual.

[ACE's Kick Start Workout, Phase II](https://www.acefitness.org/resources/everyone/blog/6595/ace-s-kick-start-workout-phase-ii/)
links that exact Front Plank library entry and uses two 15–20-second holds with
30 seconds between them as a warm-up in weeks 5–8. A separate [ACE core workout](https://www.acefitness.org/resources/everyone/blog/6280/4-week-core-workout-challenge/)
places core workouts on non-consecutive days and advises stopping or modifying
when form deteriorates. For an internal bounded candidate, TrainAI records the
lower 15-second hold, two sets, 30-second between-set rest, and non-consecutive
day recovery. These are source-backed program values, **not** a personalized
starting prescription. The upstream "as long as possible" instruction must not
override the bounded candidate.

ACE's library says to stop if low-back pain occurs. A knee-supported plank is a
different variant and has no TrainAI catalog ID. Therefore individual ability,
symptoms or needed adaptation, and an exact-ID alternative remain unresolved.
The plank stays blocked from automatic selection; a `none_reported` limitations
answer alone does not establish ability to hold the position.

## Knee-supported alternative and ability boundary — 2026-11-19

An [ACE plank description](https://www.acefitness.org/resources/everyone/blog/6087/how-to-create-a-home-gym-on-a-tight-budget/)
explicitly distinguishes forearm-and-knee support as an easier variant from
forearm-and-toe support. Its 20–60-second hold range is for that article's
plank hold and does not transfer to the existing toe-plank dose candidate.
The [ACE Front Plank library](https://www.acefitness.org/resources/everyone/exercise-library/32/front-plank/)
also instructs stopping if low-back pain occurs. The knee-supported variant
is a valid *candidate* alternative, but no exact TrainAI catalog ID or pinned
source record exists for it. It cannot yet satisfy the plan's alternative-ID
requirement.

Before considering a toe-plank plan, the app needs an explicit functional
self-report about holding that position for 15 seconds with control and without
pain. Supported answers are `can_hold_with_control`, `cannot_hold`,
`pain_or_discomfort`, and `unsure`. Missing and non-affirmative answers block
selection. An affirmative answer is still only a self-report, not medical
clearance or proof of observed form. The separate movement-limitations answer
and remaining prescription review continue to apply. No answer is inferred
from catalog `source_level`, equipment, experience, or other profile data.
The plain `plank_capability` service validates those four exact answers. The
selection gate reports a separate missing/non-affirmative capability blocker
for the front-plank ID. Even an affirmative answer leaves
`exercise_prescription_unreviewed` in place. The answer now has an owner-scoped
row, strict GET/PUT API, and private `/plank-capability` form linked from workout
readiness. The page labels the answer as a self-report and does not imply that a
workout will be selected.

## Knee-supported variant source review — 2026-12-04

The [ACE plank hold description](https://www.acefitness.org/resources/everyone/blog/6087/how-to-create-a-home-gym-on-a-tight-budget/)
confirms that forearms-and-knees is an easier support variant than forearms-and-toes.
Its 20–60-second interval does not match the already reviewed TrainAI candidate
or establish an individual starting point. A [Wrightington, Wigan and Leigh NHS
Trust leaflet](https://www.wwl.nhs.uk/media/.leaflets/6214d764c33001.70284992.pdf)
describes a knee-supported forearm plank capped at 30 seconds for five repeats,
then progresses to hands-and-toes. A separate [NHS ACL reconstruction support
programme](https://www.myplannedcare.nhs.uk/wp-content/uploads/2024/01/ACLR-Targeted-Support-Offer-Template-v2.pdf)
describes 10–30-second knee-plank holds in a rehabilitation context. Those
different doses and populations do not establish one general-fitness dose for
TrainAI users.

Decision: keep the knee-supported plank as a distinct, lower-intensity candidate,
but do not add it to the catalog or use it as an alternative ID yet. The current
six-record catalog pins provenance to Free Exercise DB; none of its locally
retained records identifies the knee-supported variant. A future addition needs
its own stable ID, a retained source with documented reuse rights, exact technique
mapping, and a separately reviewed dose/recovery and suitability policy. Until
then, `alternative_unreviewed` remains a valid blocker for `exercise-plank`.

## Reuse-rights follow-up — 2026-12-05

The [ACE description](https://www.acefitness.org/resources/everyone/blog/6087/how-to-create-a-home-gym-on-a-tight-budget/)
supports the movement distinction and gives a broad 20–60-second hold range in
a general home-workout context. That range is a relevant dose reference, but it
does not establish TrainAI's bounded starting dose, rest/recovery rule, or
suitability policy. The page is not an explicitly reusable catalog record. The
[Free Exercise DB license](https://github.com/yuhonas/free-exercise-db/blob/main/LICENSE.md)
declares an Unlicense/public-domain dedication for that repository. Its retained
TrainAI snapshot still has no exact knee-supported plank record, so that broad
license does not provide the missing source identity or technique record.

The [RepDB free-tier dataset license](https://github.com/RepDB/exercise-dataset/blob/main/LICENSE-DATA.md)
allows commercial in-app use with visible attribution, but forbids republishing
the dataset or a derivative as a dataset, repository, or API. Its exact `plank`
record instructs users to extend the legs and rise onto the toes; lowering the
knees is only the exit step. This does not document a knee-supported hold. Since
TrainAI retains source records in its public repository, importing that record
or treating its license as blanket permission for the local catalog is
inappropriate.

wger states that exercise and ingredient data can have per-item Creative Commons
licenses; its project-wide statement is not enough to establish the rights for
one exercise or its media. The candidate exercise ID and item-level attribution
were not independently verified, so no wger data or images were adopted. The
NHS leaflet describes a matching knee-supported forearm position, but its
prescription is shoulder rehabilitation guidance and cannot establish TrainAI's
general-fitness suitability or dose. Its reuse terms were not established here.

The [Army P3T at-home guide](https://www.fitness.marines.mil/Portals/211/Docs/P3T%2012%20Week%20Workout%20Guide.pdf)
also names a knee-based modified plank and describes a gradual hold progression.
However, it is explicitly a 12-week maternity-leave/postpartum exercise program.
Its population and program context are outside TrainAI's general adult fitness
scope, so its progression cannot be transferred as the general user dose.

Decision: the evidence has an exact technique description and a broad
general-fitness hold range, but no exact record with verified reusable rights
and a complete TrainAI dose/recovery/suitability review. No catalog entry or
license was inferred from a dataset-level license. Keep
`alternative_unreviewed` active.

## Fail-closed application rule

The plain `exercise_prescription_gaps` service checks each of the six reviewed
IDs against its pinned source ID, revision, name, movement type, muscle metadata,
and required equipment. It reports
variant-specific evidence mismatches where identified, plus missing suitability,
dose, rest/recovery, and alternative reviews. The exact-match plank now has a
source-backed bounded dose and recovery candidate, so only suitability and an
exact-ID alternative remain open for it. A changed identity adds
`catalog_identity_unreviewed`. The existing selector keeps its single public
`exercise_prescription_unreviewed` blocker while any gaps remain; no record is
currently eligible. This gap list is an internal review checklist, not a dose
or a user-specific clearance result.

The plain service reports exact blockers for missing training preferences,
unavailable required equipment, and a missing, unsure, or adaptation-needed
movement answer. A `none_reported` answer removes only that self-report blocker;
it is not clinical clearance. Every current exercise still receives
`exercise_prescription_unreviewed`. The selector rejects unknown IDs and any
record with blockers. No source level, equipment access, schedule pair, or
general guideline silently supplies the missing review.

The plain rule is offline and contains no account data. The private read-only
`/workout-readiness` page obtains training preferences and movement answers from
one owner-scoped database read after authentication and profile-first checks. It
shows only saved-input status, possible day-pair count, and catalog equipment
checks. It never calls a selector, chooses a day pair, or saves a workout. Future
private API or plan storage must retain strict request/response, rate, and
ownership controls.

## Verification — 2026-11-08

Five offline service checks cover all six records, complete equipment matching,
missing and uncertain answers, adaptation, unknown IDs, forged saved values, and
the refusal to select even with `none_reported`. All 214 disposable PostgreSQL
checks passed with migration round trips and owned-cluster cleanup. `pip check`
and offline catalog verification passed. No private data, schema, API, or browser
surface changed.

The later private-page increment passed 219 disposable PostgreSQL checks. Tests
cover owner isolation, profile-first access, anonymous redirect, missing/saved
inputs, and query-owner spoofing. A disposable synthetic browser session verified
the empty state after profile setup. No schema, dependency, or configured user
record changed.

On 2026-11-14, exact-source gap tests covered all six IDs and changed source,
revision, and equipment values. All 256 disposable PostgreSQL tests passed;
`pip check` and offline catalog verification passed. No schema, API, UI,
configured database record, or automatic workout plan changed.

The front-plank candidate and source-identity checks passed eight focused tests
and all 257 disposable PostgreSQL tests on 2026-11-14. Automatic exercise
selection still refuses the plank and the other five records. No schema,
private API, browser surface, or configured user data changed.

On 2026-11-19, ten focused exercise-readiness tests and all 259 disposable
PostgreSQL tests passed after adding the capability validator and gate. Tests
cover unknown, coercible, and forged answers, all non-affirmative choices, and
the continuing prescription block after an affirmative self-report. No schema,
API, browser, configured user data, or workout plan changed.

The 2026-12-04 source review reconfirmed the knee-supported plank as a different
and easier variant but found no local pinned record with suitable reusable
provenance. No candidate dose was transferred from the general or rehabilitation
sources. No code, catalog, schema, API, or private data changed.
