from datetime import date, datetime, time, timezone
import os
import unittest
from uuid import uuid4

from backend.accounts import register_account
from backend.profiles import save_profile
from backend.services.profiles import validate_profile
from backend.meal_logs import MealNotFound, list_recent_meal_logs, save_meal_log, read_meal_week
import test_accounts_database as database_tests


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL required")
class MealStorageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def owner(self):
        account = register_account("meal_" + uuid4().hex[:12], "synthetic meal password")
        save_profile(account.user_id, validate_profile(30, 175, 70, "UTC"))
        return account.user_id

    def test_same_minute_distinct_and_owner_scoped_correction(self):
        first, second = self.owner(), self.owner()
        now = datetime(2026, 12, 17, 12, tzinfo=timezone.utc)
        day, clock, rows = date(2026, 12, 17), time(12), [("food-fdc-173944", 100)]
        a = save_meal_log(first, day, clock, rows, now_utc=now)
        b = save_meal_log(first, day, clock, rows, now_utc=now)
        self.assertNotEqual(a.id, b.id)
        with self.assertRaises(MealNotFound):
            save_meal_log(second, day, clock, rows, meal_id=a.id, now_utc=now)
        corrected = save_meal_log(first, day, clock, [("food-fdc-173944", 150)], meal_id=a.id, now_utc=now)
        self.assertEqual(corrected.id, a.id)
        self.assertIn(corrected, list_recent_meal_logs(first))
        self.assertEqual(len(list_recent_meal_logs(first)), 2)
        self.assertEqual(list_recent_meal_logs(second), ())

    def test_migration_parity(self):
        from alembic.autogenerate import compare_metadata
        from alembic.migration import MigrationContext
        from backend.database import Base, get_engine
        with get_engine().connect() as connection:
            self.assertEqual(compare_metadata(MigrationContext.configure(connection), Base.metadata), [])

    def test_week_reads_all_owner_meals_not_recent_four(self):
        first, second = self.owner(), self.owner()
        now = datetime(2026, 12, 17, 12, tzinfo=timezone.utc)
        day = now.date()
        for _ in range(6):
            save_meal_log(first, day, time(12), [("food-fdc-173944", 100)], now_utc=now)
        save_meal_log(second, day, time(12), [("food-fdc-173944", 200)], now_utc=now)
        summary = read_meal_week(first, now)
        self.assertEqual((summary.recorded_dates, summary.recorded_meals, summary.energy_kcal), (1, 6, 534))
        self.assertEqual(read_meal_week(second, now).energy_kcal, 178)
        self.assertIsNone(read_meal_week(uuid4(), now))
