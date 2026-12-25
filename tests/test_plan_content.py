"""Review explicit weekly drafts using the bundled catalog and synthetic inputs."""

from dataclasses import replace
import unittest
from uuid import uuid4

from backend.catalogs import load_exercises, load_foods
from backend.services.calorie_preview import preview_calorie_adjustment
from backend.services.energy_preferences import validate_energy_preferences
from backend.services.food_preferences import validate_food_preferences
from backend.services.goals import validate_goal
from backend.services.movement_limitations import validate_movement_limitations
from backend.services.plan_changes import compare_plan_content
from backend.services.plan_revision_approval import decide_revision_approval
from backend.services.plan_revision_reasons import PlanChangeReason, explain_plan_revision, plan_change_keys
from backend.services.plan_versions import InvalidPlanApproval, PlanApprovalConflict, PlanChangeProposal, PlanVersionReference
from backend.services.plan_content import PlannedDay, PlannedExercise, PlannedMeal, PlannedPortion, review_weekly_plan_content
from backend.services.plan_readiness import review_plan_readiness
from backend.services.plan_sources import PlanTargetReference, TargetCalculationInputs, plan_source_snapshot
from backend.services.profiles import validate_profile
from backend.services.training_preferences import validate_training_preferences


class PlanContentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exercises = load_exercises()
        cls.foods = load_foods()

    def setUp(self):
        self.owner = uuid4()
        self.profile = validate_profile(30, 175, 70, "UTC")
        self.goal = validate_goal("maintain", 70, None)
        self.energy = validate_energy_preferences("male", "active", "general_adult")
        self.training = validate_training_preferences("beginner", "mostly_seated", (), (1, 3), 30)
        self.food = validate_food_preferences("mixed", "none_reported", (), "standard", 20, ("08:00",))
        self.movement = validate_movement_limitations("none_reported")
        preview = preview_calorie_adjustment(self.profile, self.energy, self.goal, 0)
        self.target = PlanTargetReference(uuid4(), self.owner, 1, "active", 0, preview.preview_kcal_per_day,
            preview.energy_method_version, preview.policy_version, TargetCalculationInputs(30, 175, 70, self.goal, self.energy))
        plank = PlannedExercise("exercise-plank", 2, None, 15, 30, "non_consecutive_days")
        meal = PlannedMeal("08:00", (PlannedPortion("food-fdc-173944", 100),))
        self.days = tuple(PlannedDay(day, (plank,) if day in (1, 3) else (), (meal,)) for day in range(1, 8))

    def review(self, days):
        return review_weekly_plan_content(days, self.training, self.food, self.movement, self.exercises, self.foods)

    def snapshot(self, **changes):
        args = dict(owner_id=self.owner, profile=self.profile, goal=self.goal, training=self.training,
                    food=self.food, energy=self.energy, movement=self.movement, target=self.target,
                    exercises=self.exercises, foods=self.foods)
        return plan_source_snapshot(**(args | changes))

    def test_structure_is_reviewed_with_current_selection_blockers(self):
        result = self.review(self.days)
        self.assertEqual(len(result.daily_nutrition), 7)
        self.assertEqual(result.daily_nutrition[0].energy_kcal, 89)
        self.assertIn("exercise_prescription_unreviewed", {issue.code for issue in result.selection_issues})
        self.assertIn("composition_unreviewed", {issue.code for issue in result.selection_issues})
        self.assertEqual(result.digest, self.review(tuple(reversed(self.days))).digest)

    def test_invalid_schedule_meals_and_doses(self):
        with self.assertRaises(ValueError):
            self.review(self.days[:-1])
        for changed in (replace(self.days[0], weekday=2), replace(self.days[0], meals=()),
                        replace(self.days[0], exercises=(replace(self.days[0].exercises[0], hold_seconds=True),)),
                        replace(self.days[0], meals=(PlannedMeal("08:00", (PlannedPortion("unknown", 1),)),))):
            with self.assertRaises(ValueError):
                self.review((changed, *self.days[1:]))
        adjacent = tuple(replace(day, exercises=self.days[0].exercises if day.weekday in (1, 2) else ())
                         for day in self.days)
        with self.assertRaises(ValueError):
            self.review(adjacent)

    def test_session_timing_distinguishes_holds_rest_and_untimed_repetitions(self):
        result = self.review(self.days)
        self.assertEqual(tuple(item.weekday for item in result.session_timing), (1, 3))
        first = result.session_timing[0]
        self.assertEqual((first.available_seconds, first.known_seconds, first.seconds_after_known_work),
                         (1800, 60, 1740))
        self.assertFalse(first.has_untimed_repetitions)

        squat = PlannedExercise("exercise-bodyweight-squat", 3, 8, None, 45, "non_consecutive_days")
        mixed = replace(self.days[0], exercises=(*self.days[0].exercises, squat))
        timing = self.review((mixed, *self.days[1:])).session_timing[0]
        self.assertEqual(timing.known_seconds, 150)
        self.assertTrue(timing.has_untimed_repetitions)
        self.assertEqual(timing.seconds_after_known_work, 1650)

    def test_known_session_duration_cannot_exceed_available_time(self):
        too_long = replace(self.days[0].exercises[0], sets=20, hold_seconds=100, rest_seconds=30)
        with self.assertRaisesRegex(ValueError, "exceed the available session duration"):
            self.review((replace(self.days[0], exercises=(too_long,)), *self.days[1:]))

    def test_shopping_items_sum_exact_food_ids_without_converting_preparation(self):
        meal = PlannedMeal("08:00", (PlannedPortion("food-fdc-168877", 25),
                                      PlannedPortion("food-fdc-168878", 50)))
        days = tuple(replace(day, meals=(meal,)) for day in self.days)
        result = self.review(days)
        items = {item.food_id: item for item in result.shopping_items}
        self.assertEqual(len(items), 2)
        self.assertEqual(items["food-fdc-168877"].grams, 175)
        self.assertEqual(items["food-fdc-168878"].grams, 350)
        self.assertNotEqual(items["food-fdc-168877"].preparation_state,
                            items["food-fdc-168878"].preparation_state)
        self.assertEqual(result.shopping_items, self.review(tuple(reversed(days))).shopping_items)
        self.assertIn("composition_unreviewed", {issue.code for issue in result.selection_issues})

    def test_plan_changes_report_doses_portions_and_order(self):
        old = self.review(self.days)
        self.assertEqual(compare_plan_content(old, old), ())
        changed_exercise = replace(self.days[0].exercises[0], hold_seconds=20)
        changed_meal = PlannedMeal("08:00", (PlannedPortion("food-fdc-173944", 150),))
        changed_day = replace(self.days[0], exercises=(changed_exercise,), meals=(changed_meal,))
        new = self.review((changed_day, *self.days[1:]))
        changes = compare_plan_content(old, new)
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0].weekday, 1)
        self.assertEqual(changes[0].exercises[0].before.hold_seconds, 15)
        self.assertEqual(changes[0].exercises[0].after.hold_seconds, 20)
        self.assertEqual(changes[0].meals[0].after.portions[0].grams, 150)
        self.assertFalse(changes[0].exercise_order_changed)

        squat = PlannedExercise("exercise-bodyweight-squat", 2, 8, None, 30, "non_consecutive_days")
        mixed = replace(self.days[0], exercises=(*self.days[0].exercises, squat))
        reversed_day = replace(mixed, exercises=tuple(reversed(mixed.exercises)))
        reordered = compare_plan_content(self.review((mixed, *self.days[1:])),
                                         self.review((reversed_day, *self.days[1:])))
        self.assertTrue(reordered[0].exercise_order_changed)
        self.assertEqual(reordered[0].exercises, ())

    def test_plan_changes_report_added_and_removed_items(self):
        old = self.review(self.days)
        squat = PlannedExercise("exercise-bodyweight-squat", 2, 8, None, 30, "non_consecutive_days")
        changed = replace(self.days[0], exercises=(squat,))
        changes = compare_plan_content(old, self.review((changed, *self.days[1:])))
        by_id = {entry.exercise_id: entry for entry in changes[0].exercises}
        self.assertIsNone(by_id["exercise-bodyweight-squat"].before)
        self.assertIsNone(by_id["exercise-plank"].after)
        with self.assertRaises(ValueError):
            compare_plan_content(replace(old, days=old.days[:-1]), old)

    def test_revision_reasons_bind_exact_changes_and_proposal(self):
        old = self.review(self.days)
        meal = PlannedMeal("08:00", (PlannedPortion("food-fdc-173944", 150),))
        new = self.review((replace(self.days[0], meals=(meal,)), *self.days[1:]))
        base = PlanVersionReference(uuid4(), self.owner, uuid4(), 1, old.digest, "active")
        proposal = PlanChangeProposal(uuid4(), self.owner, base.id, "a" * 64, new.digest, "pending")
        keys = plan_change_keys(compare_plan_content(old, new))
        reasons = tuple(PlanChangeReason(key, "Adjust the requested portion.") for key in keys)
        result = explain_plan_revision(base, proposal, old, new, reasons)
        self.assertEqual(result.proposed_digest, new.digest)
        self.assertEqual(result.reasons, reasons)
        self.assertNotEqual(result.digest, explain_plan_revision(
            base, proposal, old, new, (replace(reasons[0], explanation="User requested more."),)).digest)
        for bad_base, bad_proposal, bad_reasons in (
            (replace(base, owner_id=uuid4()), proposal, reasons),
            (base, replace(proposal, base_version_id=uuid4()), reasons),
            (base, replace(proposal, plan_digest=old.digest), reasons),
            (base, proposal, ()),
            (base, proposal, (replace(reasons[0], explanation=" "),)),
        ):
            with self.assertRaises(ValueError):
                explain_plan_revision(bad_base, bad_proposal, old, new, bad_reasons)

    def test_revision_approval_requires_fresh_ready_content_and_bound_reasons(self):
        old = self.review(self.days)
        meal = PlannedMeal("08:00", (PlannedPortion("food-fdc-173944", 150),))
        days = (replace(self.days[0], meals=(meal,)), *self.days[1:])
        new = self.review(days)
        review = review_plan_readiness(self.owner, days, self.profile, self.goal, self.training,
            self.food, self.energy, self.movement, self.target, self.exercises, self.foods)
        base = PlanVersionReference(uuid4(), self.owner, uuid4(), 1, old.digest, "active")
        proposal = PlanChangeProposal(uuid4(), self.owner, base.id, review.source_digest, new.digest, "pending")
        reasons = tuple(PlanChangeReason(key, "Requested portion change.")
                        for key in plan_change_keys(compare_plan_content(old, new)))
        explanation = explain_plan_revision(base, proposal, old, new, reasons)
        def decide(current, why=explanation, confirmed=True):
            return decide_revision_approval(proposal, base, None, current, old, new, why, confirmed=confirmed)

        with self.assertRaises(PlanApprovalConflict):
            decide(review)
        # Simulate a future policy passing for the approval decision only.
        ready = replace(review, issues=())
        self.assertEqual(decide(ready).new_version_number, 2)
        for bad in (replace(ready, owner_id=uuid4()), replace(ready, source_digest="b" * 64),
                    replace(ready, content_digest=old.digest)):
            with self.assertRaises(PlanApprovalConflict):
                decide(bad)
        with self.assertRaises(PlanApprovalConflict):
            decide(ready, replace(explanation, digest="c" * 64))
        with self.assertRaises(InvalidPlanApproval):
            decide(ready, confirmed=False)
        approved = replace(proposal, status="approved")
        version = PlanVersionReference(uuid4(), self.owner, proposal.id, 2, new.digest, "active")
        retry = decide_revision_approval(approved, version, version, None, None, None, None, confirmed=True)
        self.assertEqual(retry.existing_version_id, version.id)

    def test_source_fingerprint_and_target_consistency(self):
        source = self.snapshot()
        self.assertEqual(source.digest, self.snapshot(exercises=tuple(reversed(self.exercises)),
                                                     foods=tuple(reversed(self.foods))).digest)
        self.assertNotEqual(source.digest, self.snapshot(training=replace(self.training, session_minutes=40)).digest)
        with self.assertRaises(ValueError):
            self.snapshot(target=replace(self.target, owner_id=uuid4()))
        with self.assertRaises(ValueError):
            self.snapshot(profile=replace(self.profile, weight_kg=71.0))
        with self.assertRaises(ValueError):
            self.snapshot(target=replace(self.target, kcal_per_day=self.target.kcal_per_day + 1))

    def test_readiness_binds_sources_content_and_reports_energy(self):
        result = review_plan_readiness(self.owner, self.days, self.profile, self.goal, self.training,
            self.food, self.energy, self.movement, self.target, self.exercises, self.foods)
        self.assertEqual(result.source_digest, self.snapshot().digest)
        self.assertEqual(result.content_digest, self.review(self.days).digest)
        self.assertFalse(result.ready_for_proposal)
        self.assertEqual(result.session_timing, self.review(self.days).session_timing)
        self.assertEqual(result.shopping_items, self.review(self.days).shopping_items)
        self.assertEqual(result.energy_differences[0].difference_kcal, 89 - self.target.kcal_per_day)
        codes = {issue.code for issue in result.issues}
        self.assertIn("composition_unreviewed", codes)
        self.assertIn("session_duration_policy_unreviewed", codes)
        self.assertIn("nutrition_target_policy_unreviewed", codes)

    def test_readiness_preserves_unknown_energy_and_rejects_stale_target(self):
        foods = tuple(replace(item, energy_kcal=None) if item.id == "food-fdc-173944" else item for item in self.foods)
        result = review_plan_readiness(self.owner, self.days, self.profile, self.goal, self.training,
            self.food, self.energy, self.movement, self.target, self.exercises, foods)
        self.assertIsNone(result.energy_differences[0].planned_kcal)
        self.assertIsNone(result.energy_differences[0].difference_kcal)
        self.assertIn("daily_nutrients_unknown", {issue.code for issue in result.issues})
        with self.assertRaises(ValueError):
            review_plan_readiness(self.owner, self.days, replace(self.profile, weight_kg=71.0), self.goal,
                self.training, self.food, self.energy, self.movement, self.target, self.exercises, foods)
