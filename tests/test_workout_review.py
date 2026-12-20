"""Weekly workout observations preserve dates, units and owner boundaries."""

from datetime import date, datetime, timedelta, timezone
import os
import unittest
from uuid import uuid4

from backend.accounts import register_account
from backend.database import close_database, session_scope
from backend.models import WorkoutLogSet
from backend.profiles import save_profile
from backend.services.profiles import validate_profile
from backend.services.workout_experiences import WorkoutExperienceDetails
from backend.services.workout_logs import LoggedWorkoutSet, WorkoutLogDetails
from backend.services.workout_review import summarize_workout_week
from backend.workout_experiences import save_workout_experience
from backend.workout_log_entries import save_workout_log
from backend.workout_reviews import read_workout_review
import test_accounts_database as database_tests


class WorkoutReviewRulesTests(unittest.TestCase):
    def test_units_dates_and_independent_reports(self):
        monday = date(2026, 12, 14)
        today = monday + timedelta(days=2)
        logs = (
            WorkoutLogDetails(monday, "exercise-bodyweight-squat", (LoggedWorkoutSet(10, None),)),
            WorkoutLogDetails(today, "exercise-bodyweight-squat", (LoggedWorkoutSet(8, None),)),
            WorkoutLogDetails(today, "exercise-plank", (LoggedWorkoutSet(None, 20),)),
        )
        reports = (WorkoutExperienceDetails(monday + timedelta(days=1), "unsure", None),
                   WorkoutExperienceDetails(today, None, "high"))
        result = summarize_workout_week(today, logs, reports)
        self.assertEqual((result.week_start, result.week_end), (monday, monday + timedelta(days=6)))
        self.assertEqual((result.workout_dates, result.exercise_records, result.completed_sets), (2, 3, 3))
        self.assertEqual([(e.repetitions, e.hold_seconds) for e in result.exercises], [(18, None), (None, 20)])
        self.assertEqual(dict(result.difficulty_counts)["unsure"], 1)
        self.assertEqual((result.experience_dates, result.omitted_difficulty, result.omitted_fatigue), (2, 1, 1))
        empty = summarize_workout_week(today, (), ())
        self.assertEqual((empty.workout_dates, empty.experience_dates, empty.exercises), (0, 0, ()))

    def test_invalid_duplicates_dates_and_set_modes_fail(self):
        today = date(2026, 12, 14)
        log = WorkoutLogDetails(today, "exercise-plank", (LoggedWorkoutSet(None, 30),))
        report = WorkoutExperienceDetails(today, "easy", None)
        for logs, reports in (
            ((log, log), ()), ((), (report, report)),
            ((WorkoutLogDetails(today - timedelta(days=1), log.exercise_id, log.sets),), ()),
            ((WorkoutLogDetails(today, log.exercise_id, (LoggedWorkoutSet(5, None),)),), ()),
            ((), (WorkoutExperienceDetails(today + timedelta(days=1), "easy", None),)),
        ):
            with self.subTest(logs=logs, reports=reports), self.assertRaises(ValueError):
                summarize_workout_week(today, logs, reports)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class WorkoutReviewStorageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    @classmethod
    def tearDownClass(cls):
        close_database()

    def owner(self, zone="UTC"):
        identity = register_account("weekly_workout_" + uuid4().hex[:12], "synthetic review password")
        save_profile(identity.user_id, validate_profile(30, 175, 70, zone))
        return identity.user_id

    def test_local_week_owner_isolation_and_missing_profile(self):
        seoul, utc = self.owner("Asia/Seoul"), self.owner()
        now = datetime(2026, 12, 20, 16, 30, tzinfo=timezone.utc)
        monday = date(2026, 12, 21)
        save_workout_log(seoul, WorkoutLogDetails(monday, "exercise-plank", (LoggedWorkoutSet(None, 25),)), now)
        save_workout_experience(seoul, WorkoutExperienceDetails(monday, None, "unsure"), now)
        self.assertIsNone(read_workout_review(uuid4(), now))
        self.assertEqual(read_workout_review(utc, now).workout_dates, 0)
        result = read_workout_review(seoul, now)
        self.assertEqual((result.week_start, result.workout_dates, result.experience_dates), (monday, 1, 1))
        self.assertEqual(result.exercises[0].hold_seconds, 25)
        self.assertEqual(dict(result.fatigue_counts)["unsure"], 1)
        with self.assertRaises(ValueError):
            read_workout_review(seoul, datetime(2026, 12, 21))

    def test_complete_week_exceeds_recent_list_and_incomplete_sets_fail(self):
        owner = self.owner()
        now = datetime(2026, 12, 20, 12, tzinfo=timezone.utc)
        ids = ("exercise-bodyweight-squat", "exercise-pushups", "exercise-pullups", "exercise-plank")
        for offset in range(6):
            for exercise in ids:
                value = LoggedWorkoutSet(None, 20) if exercise == "exercise-plank" else LoggedWorkoutSet(8, None)
                save_workout_log(owner, WorkoutLogDetails(now.date() - timedelta(days=offset), exercise, (value,)), now)
        result = read_workout_review(owner, now)
        self.assertEqual((result.workout_dates, result.exercise_records, result.completed_sets), (6, 24, 24))
        with session_scope() as session:
            session.add(WorkoutLogSet(user_id=owner, local_date=now.date(), exercise_id="exercise-one-arm-dumbbell-row",
                                      set_number=2, repetitions=8))
        with self.assertRaises(ValueError):
            read_workout_review(owner, now)
