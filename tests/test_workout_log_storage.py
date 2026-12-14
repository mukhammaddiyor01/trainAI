"""Workout logs store only bounded owner-reported sets and local dates."""

from datetime import date, datetime, timedelta, timezone
import os
import unittest
from uuid import uuid4

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError

from backend.accounts import register_account
from backend.database import close_database, session_scope
from backend.models import Profile, WorkoutLogSet
from backend.profiles import save_profile
from backend.services.catalogs import ExerciseDetails
from backend.services.profiles import validate_profile
from backend.services.workout_logs import (
    InvalidWorkoutLog,
    LoggedWorkoutSet,
    WorkoutLogDetails,
    WorkoutSetInput,
    validate_workout_log,
)
from backend.catalogs import load_exercises
from backend.workout_log_entries import (
    WorkoutLogProfileRequired,
    list_recent_workout_logs,
    save_workout_log,
)
import test_accounts_database as database_tests


class WorkoutLogRuleTests(unittest.TestCase):
    def setUp(self):
        exercises = {exercise.id: exercise for exercise in load_exercises()}
        self.squat = exercises["exercise-bodyweight-squat"]
        self.plank = exercises["exercise-plank"]

    def test_dynamic_and_static_report_values_are_distinct(self):
        today = date(2026, 12, 14)
        dynamic = validate_workout_log(today, self.squat, [WorkoutSetInput(8, None)], today)
        static = validate_workout_log(today, self.plank, [WorkoutSetInput(None, 30)], today)
        self.assertEqual(dynamic.sets, (LoggedWorkoutSet(8, None),))
        self.assertEqual(static.sets, (LoggedWorkoutSet(None, 30),))

    def test_unknown_identity_future_date_and_mismatched_values_fail(self):
        today = date(2026, 12, 14)
        with self.assertRaises(InvalidWorkoutLog):
            validate_workout_log(today + timedelta(days=1), self.squat,
                                 [WorkoutSetInput(8, None)], today)
        with self.assertRaises(InvalidWorkoutLog):
            validate_workout_log(today, self.plank, [WorkoutSetInput(8, None)], today)
        forged = ExerciseDetails(**{**self.squat.__dict__, "name": "Forged movement"})
        with self.assertRaises(InvalidWorkoutLog):
            validate_workout_log(today, forged, [WorkoutSetInput(8, None)], today)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class WorkoutLogStorageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    @classmethod
    def tearDownClass(cls):
        close_database()

    def owner(self, zone="UTC"):
        identity = register_account("workout_store_" + uuid4().hex[:12], "synthetic workout password")
        save_profile(identity.user_id, validate_profile(30, 175, 70, zone))
        return identity.user_id

    def test_timezone_owner_isolation_correction_and_profile_first(self):
        seoul, utc = self.owner("Asia/Seoul"), self.owner("UTC")
        now = datetime(2026, 12, 13, 16, 30, tzinfo=timezone.utc)
        seoul_day = date(2026, 12, 14)
        entry = WorkoutLogDetails(seoul_day, "exercise-bodyweight-squat", (
            LoggedWorkoutSet(10, None), LoggedWorkoutSet(8, None),
        ))
        self.assertEqual(save_workout_log(seoul, entry, now), entry)
        self.assertEqual(list_recent_workout_logs(utc), ())
        with self.assertRaises(InvalidWorkoutLog):
            save_workout_log(utc, entry, now)
        corrected = WorkoutLogDetails(seoul_day, entry.exercise_id, (LoggedWorkoutSet(9, None),))
        self.assertEqual(save_workout_log(seoul, corrected, now), corrected)
        self.assertEqual(list_recent_workout_logs(seoul), (corrected,))
        with self.assertRaises(WorkoutLogProfileRequired):
            save_workout_log(uuid4(), entry, now)

    def test_recent_history_is_bounded_and_database_rejects_invalid_sets(self):
        owner = self.owner()
        now = datetime(2026, 12, 14, 12, tzinfo=timezone.utc)
        for offset in range(25):
            save_workout_log(owner, WorkoutLogDetails(
                now.date() - timedelta(days=offset), "exercise-bodyweight-squat",
                (LoggedWorkoutSet(10, None),),
            ), now)
        recent = list_recent_workout_logs(owner)
        self.assertEqual(len(recent), 20)
        self.assertEqual(recent[0].local_date, now.date())
        self.assertEqual(recent[-1].local_date, now.date() - timedelta(days=19))
        with self.assertRaises(IntegrityError):
            with session_scope() as session:
                session.add(WorkoutLogSet(
                    user_id=owner, local_date=now.date(), exercise_id="exercise-plank",
                    set_number=21, repetitions=0, hold_seconds=10,
                ))

    def test_profile_cascade_removes_only_owners_workout_sets(self):
        first, second = self.owner(), self.owner()
        now = datetime(2026, 12, 14, 12, tzinfo=timezone.utc)
        entry = WorkoutLogDetails(now.date(), "exercise-bodyweight-squat", (LoggedWorkoutSet(5, None),))
        save_workout_log(first, entry, now)
        save_workout_log(second, entry, now)
        with session_scope() as session:
            session.execute(delete(Profile).where(Profile.user_id == first))
            self.assertEqual(session.scalar(select(func.count()).select_from(WorkoutLogSet)
                                            .where(WorkoutLogSet.user_id == first)), 0)
            self.assertEqual(session.scalar(select(func.count()).select_from(WorkoutLogSet)
                                            .where(WorkoutLogSet.user_id == second)), 1)

    def test_migration_matches_workout_log_model(self):
        from alembic.autogenerate import compare_metadata
        from alembic.migration import MigrationContext
        from backend.database import Base, get_engine

        with get_engine().connect() as connection:
            self.assertEqual(compare_metadata(MigrationContext.configure(connection), Base.metadata), [])


if __name__ == "__main__":
    unittest.main()
