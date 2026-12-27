"""Independent coverage for weekly macronutrient totals."""

from dataclasses import replace
import unittest

from backend.services.plan_content import DailyPlanNutrition
from backend.services.plan_readiness import summarize_weekly_macronutrients


class WeeklyMacronutrientTests(unittest.TestCase):
    def days(self):
        return tuple(DailyPlanNutrition(day, 2000, 100, 50, 250) for day in range(1, 8))

    def test_complete_week_and_independent_missing_values(self):
        days = self.days()
        days = (replace(days[0], protein_g=None, fat_g=0),) + days[1:]
        protein, fat, carbohydrate = summarize_weekly_macronutrients(days)
        self.assertEqual((protein.known_days, protein.weekly_grams), (6, None))
        self.assertEqual((fat.known_days, fat.weekly_grams), (7, 300))
        self.assertEqual((carbohydrate.known_days, carbohydrate.weekly_grams), (7, 1750))

    def test_invalid_days_and_values_are_rejected(self):
        days = self.days()
        for invalid in (days[:6], days[:6] + (days[0],),
                        (replace(days[0], fat_g=-1),) + days[1:],
                        (replace(days[0], protein_g=float("nan")),) + days[1:],
                        (replace(days[0], carbohydrate_g=True),) + days[1:]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                summarize_weekly_macronutrients(invalid)
