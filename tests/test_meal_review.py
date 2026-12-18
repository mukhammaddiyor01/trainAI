from dataclasses import replace
from datetime import date, time, timedelta
import unittest

from backend.catalogs import load_foods
from backend.services.meal_logs import validate_meal_log
from backend.services.meal_review import compare_recorded_energy, summarize_meal_week


class MealReviewTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 18)
        self.meal = validate_meal_log(self.today, time(12), [("food-fdc-173944", 100)], load_foods(), self.today)

    def test_empty_and_multiple_meals(self):
        empty = summarize_meal_week(self.today, ())
        self.assertIsNone(empty.energy_kcal)
        result = summarize_meal_week(self.today, (self.meal, self.meal))
        self.assertEqual((result.recorded_dates, result.recorded_meals, result.energy_kcal), (1, 2, 178))
        self.assertEqual(result.week_start.weekday(), 0)

    def test_unknown_and_outside_week(self):
        unknown = replace(self.meal, nutrition=replace(self.meal.nutrition, protein_g=None))
        self.assertIsNone(summarize_meal_week(self.today, (self.meal, unknown)).protein_g)
        for day in (self.today + timedelta(days=1), self.today - timedelta(days=5)):
            with self.assertRaises(ValueError):
                summarize_meal_week(self.today, (replace(self.meal, local_date=day),))

    def test_current_target_reference_uses_recorded_dates_only(self):
        earlier = replace(self.meal, local_date=self.today - timedelta(days=1))
        summary = summarize_meal_week(self.today, (self.meal, self.meal, earlier))
        comparison = compare_recorded_energy(summary, 2, 2000)
        self.assertEqual((comparison.recorded_average_kcal, comparison.difference_kcal), (133.5, -1866.5))
        empty = compare_recorded_energy(summarize_meal_week(self.today, ()), 1, 2000)
        self.assertIsNone(empty.difference_kcal)
        unknown = replace(self.meal, nutrition=replace(self.meal.nutrition, energy_kcal=None))
        self.assertIsNone(compare_recorded_energy(summarize_meal_week(self.today, (unknown,)), 1, 2000).recorded_average_kcal)
        for version, target in ((0, 2000), (True, 2000), (1, float('nan')), (1, -1)):
            with self.assertRaises(ValueError):
                compare_recorded_energy(summary, version, target)
