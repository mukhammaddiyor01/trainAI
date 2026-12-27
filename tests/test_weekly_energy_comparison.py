"""Weekly energy comparisons retain missing days and daily variation."""

import unittest

from backend.services.plan_readiness import DailyEnergyDifference, compare_weekly_energy


class WeeklyEnergyComparisonTests(unittest.TestCase):
    def days(self, values, target=2000):
        return tuple(DailyEnergyDifference(i, value, None if value is None else value - target)
                     for i, value in enumerate(values, 1))

    def test_net_difference_does_not_hide_daily_variation(self):
        result = compare_weekly_energy(self.days([2100, 1900, 2000, 2000, 2000, 2000, 2000]), 2000)
        self.assertEqual(result.known_days, 7)
        self.assertEqual(result.planned_kcal, 14000)
        self.assertEqual(result.difference_kcal, 0)
        self.assertAlmostEqual(result.mean_absolute_daily_difference_kcal, 200 / 7)

    def test_unknown_day_keeps_weekly_totals_unknown(self):
        result = compare_weekly_energy(self.days([2000] * 6 + [None]), 2000)
        self.assertEqual(result.known_days, 6)
        self.assertEqual(result.target_kcal, 14000)
        self.assertIsNone(result.planned_kcal)
        self.assertIsNone(result.difference_kcal)
        self.assertIsNone(result.mean_absolute_daily_difference_kcal)

    def test_invalid_and_inconsistent_values_are_rejected(self):
        valid = self.days([2000] * 7)
        for target in (0, -1, float("nan"), float("inf"), True):
            with self.subTest(target=target), self.assertRaises(ValueError):
                compare_weekly_energy(valid, target)
        for invalid in (valid[:6], valid[:6] + (valid[0],),
                        (DailyEnergyDifference(1, None, 0),) + valid[1:],
                        (DailyEnergyDifference(1, 2000, 10),) + valid[1:],
                        (DailyEnergyDifference(1, float("nan"), 0),) + valid[1:]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                compare_weekly_energy(invalid, 2000)
