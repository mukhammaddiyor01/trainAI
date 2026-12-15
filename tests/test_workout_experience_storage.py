"""Private workout-day reports use owner-local dates and constrained storage."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
import os
import unittest
from uuid import uuid4

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError

from backend.accounts import register_account
from backend.database import session_scope
from backend.models import Profile, WorkoutExperience
from backend.profiles import save_profile
from backend.services.profiles import validate_profile
from backend.services.workout_experiences import InvalidWorkoutExperience, WorkoutExperienceDetails
from backend.workout_experiences import (
    WorkoutExperienceProfileRequired, list_recent_workout_experiences, save_workout_experience,
)
import test_accounts_database as database_tests


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class WorkoutExperienceStorageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def owner(self, zone="UTC"):
        identity = register_account("experience_" + uuid4().hex[:12], "synthetic experience password")
        save_profile(identity.user_id, validate_profile(30, 175, 70, zone))
        return identity.user_id

    def test_local_date_isolation_correction_and_profile_first(self):
        seoul, utc = self.owner("Asia/Seoul"), self.owner()
        now = datetime(2026, 12, 13, 16, 30, tzinfo=timezone.utc)
        original = WorkoutExperienceDetails(date(2026, 12, 14), "hard", None)
        self.assertEqual(save_workout_experience(seoul, original, now), original)
        self.assertEqual(list_recent_workout_experiences(utc), ())
        with self.assertRaises(InvalidWorkoutExperience):
            save_workout_experience(utc, original, now)
        with self.assertRaises(WorkoutExperienceProfileRequired):
            save_workout_experience(uuid4(), original, now)
        with self.assertRaises(InvalidWorkoutExperience):
            save_workout_experience(seoul, WorkoutExperienceDetails(original.local_date, "bad", None), now)
        self.assertEqual(list_recent_workout_experiences(seoul), (original,))
        corrected = WorkoutExperienceDetails(original.local_date, None, "unsure")
        self.assertEqual(save_workout_experience(seoul, corrected, now), corrected)
        save_profile(seoul, validate_profile(30, 175, 70, "UTC"))
        self.assertEqual(list_recent_workout_experiences(seoul), (corrected,))

    def test_bounded_history_and_concurrent_complete_updates(self):
        owner = self.owner()
        now = datetime(2026, 12, 14, 12, tzinfo=timezone.utc)
        for offset in range(33):
            save_workout_experience(owner, WorkoutExperienceDetails(now.date() - timedelta(days=offset), "easy", None), now)
        recent = list_recent_workout_experiences(owner)
        self.assertEqual(len(recent), 30)
        self.assertEqual(recent[-1].local_date, now.date() - timedelta(days=29))
        reports = (WorkoutExperienceDetails(now.date(), "hard", "high"),
                   WorkoutExperienceDetails(now.date(), None, "low"))
        with ThreadPoolExecutor(max_workers=2) as executor:
            list(executor.map(lambda report: save_workout_experience(owner, report, now), reports))
        self.assertIn(list_recent_workout_experiences(owner)[0], reports)

    def test_database_constraints_and_cascade(self):
        first, second = self.owner(), self.owner()
        day = date(2026, 12, 14)
        with session_scope() as session:
            session.add_all((WorkoutExperience(user_id=first, local_date=day, difficulty="easy"),
                             WorkoutExperience(user_id=second, local_date=day, fatigue="unsure")))
        for values in ({"user_id": first, "local_date": day, "difficulty": "hard"},
                       {"user_id": first, "local_date": day - timedelta(days=1)},
                       {"user_id": first, "local_date": day - timedelta(days=1), "difficulty": "bad"},
                       {"user_id": first, "local_date": day - timedelta(days=1), "fatigue": "bad"},
                       {"user_id": uuid4(), "local_date": day, "fatigue": "low"}):
            with self.subTest(values=values), self.assertRaises(IntegrityError):
                with session_scope() as session:
                    session.add(WorkoutExperience(**values))
        with session_scope() as session:
            session.execute(delete(Profile).where(Profile.user_id == first))
            for owner, count in ((first, 0), (second, 1)):
                self.assertEqual(session.scalar(select(func.count()).select_from(WorkoutExperience)
                                                .where(WorkoutExperience.user_id == owner)), count)

    def test_migration_matches_model(self):
        from alembic.autogenerate import compare_metadata
        from alembic.migration import MigrationContext
        from backend.database import Base, get_engine

        with get_engine().connect() as connection:
            self.assertEqual(compare_metadata(MigrationContext.configure(connection), Base.metadata), [])
