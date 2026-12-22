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
from backend.services.plan_content import PlannedDay, PlannedExercise, PlannedMeal, PlannedPortion, review_weekly_plan_content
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
