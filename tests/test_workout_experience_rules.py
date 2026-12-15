"""Tests for explicit workout-day self-reports without persistence."""

from dataclasses import FrozenInstanceError
from datetime import date, datetime, timedelta
import unittest

from backend.services.workout_experiences import (
    DIFFICULTY_CHOICES,
    FATIGUE_CHOICES,
    InvalidWorkoutExperience,
    validate_workout_experience,
)


class WorkoutExperienceRulesTests(unittest.TestCase):
    today = date(2026, 12, 15)

    def test_all_explicit_combinations_and_partial_reports(self):
        for difficulty in (*DIFFICULTY_CHOICES, None):
            for fatigue in (*FATIGUE_CHOICES, None):
                if difficulty is None and fatigue is None:
                    continue
                with self.subTest(difficulty=difficulty, fatigue=fatigue):
                    report = validate_workout_experience(self.today, difficulty, fatigue, self.today)
                    self.assertEqual((report.local_date, report.difficulty, report.fatigue),
                                     (self.today, difficulty, fatigue))
                    with self.assertRaises(FrozenInstanceError):
                        report.fatigue = "low"

    def test_missing_and_unsure_are_distinct(self):
        partial = validate_workout_experience(self.today, "unsure", None, self.today)
        explicit = validate_workout_experience(self.today, "unsure", "unsure", self.today)
        self.assertIsNone(partial.fatigue)
        self.assertNotEqual(partial, explicit)
        with self.assertRaises(InvalidWorkoutExperience):
            validate_workout_experience(self.today, None, None, self.today)

    def test_choices_are_exact_and_strict(self):
        for invalid in ("", "Easy", " easy", "unknown", 1, True, [], {}):
            for field in ("difficulty", "fatigue"):
                with self.subTest(field=field, value=invalid):
                    values = {"difficulty": "easy", "fatigue": "low"}
                    values[field] = invalid
                    with self.assertRaises(InvalidWorkoutExperience):
                        validate_workout_experience(self.today, **values, today=self.today)

    def test_dates_must_be_explicit_local_dates_not_future(self):
        yesterday = self.today - timedelta(days=1)
        self.assertEqual(validate_workout_experience(yesterday, "hard", None, self.today).local_date,
                         yesterday)
        for local_date, today in ((self.today + timedelta(days=1), self.today),
                                  ("2026-12-15", self.today),
                                  (datetime(2026, 12, 15), self.today),
                                  (self.today, None), (self.today, datetime(2026, 12, 15))):
            with self.subTest(local_date=local_date, today=today):
                with self.assertRaises(InvalidWorkoutExperience):
                    validate_workout_experience(local_date, "easy", None, today)
