from dataclasses import replace
from datetime import date, time, timedelta
import unittest

from backend.catalogs import load_foods
from backend.services.meal_logs import validate_meal_log
from backend.services.meal_review import summarize_meal_week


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
