"""Explicit meal reports preserve catalog identity and unknown nutrients."""

from dataclasses import FrozenInstanceError, replace
from datetime import date, datetime, time, timezone, timedelta
import unittest

from backend.catalogs import load_foods
from backend.services.meal_logs import InvalidMealLog, validate_meal_log


class MealLogRulesTests(unittest.TestCase):
    def setUp(self):
        self.foods = load_foods()
        self.day = date(2026, 12, 16)
        self.rows = [("food-fdc-173944", 150), ("food-fdc-168878", 200)]

    def test_explicit_portions_and_immutable_result(self):
        report = validate_meal_log(self.day, time(12, 30), self.rows, self.foods, self.day)
        self.assertAlmostEqual(report.nutrition.energy_kcal, 393.5)
        self.assertEqual(report.nutrition.portions[1].preparation_state, "cooked")
        self.rows.clear()
        self.assertEqual(len(report.nutrition.portions), 2)
        with self.assertRaises(FrozenInstanceError):
            report.local_time = time(10)

    def test_unknown_nutrient_is_preserved(self):
        foods = (replace(self.foods[0], protein_g=None), *self.foods[1:])
        report = validate_meal_log(self.day, time(0), [(foods[0].id, 100)], foods, self.day)
        self.assertIsNone(report.nutrition.protein_g)
        self.assertIsNotNone(report.nutrition.energy_kcal)

    def test_invalid_dates_times_and_portions_fail(self):
        for day in (self.day + timedelta(days=1), "2026-12-16", datetime(2026, 12, 16)):
            with self.assertRaises(InvalidMealLog):
                validate_meal_log(day, time(12), self.rows, self.foods, self.day)
        for clock in ("12:00", time(12, 0, 1), time(12, tzinfo=timezone.utc), time(1, fold=1)):
            with self.assertRaises(InvalidMealLog):
                validate_meal_log(self.day, clock, self.rows, self.foods, self.day)
        for rows in ([], [("unknown", 10)], [(self.foods[0].id, True)], [(self.foods[0].id, float("nan"))]):
            with self.assertRaises(InvalidMealLog):
                validate_meal_log(self.day, time(12), rows, self.foods, self.day)
