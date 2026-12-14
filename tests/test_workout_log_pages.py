"""Workout-log page stays private, profile-first, and explicitly user-reported."""

from datetime import datetime, timezone
import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import create_app
import test_accounts_database as database_tests


ORIGIN = {"origin": "http://127.0.0.1"}


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class WorkoutLogPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    @classmethod
    def tearDownClass(cls):
        database_tests.AccountDatabaseTests.tearDownClass()

    def sign_in(self, client):
        credentials = {
            "username": "workout_page_" + uuid4().hex[:14],
            "password": "synthetic workout page password",
        }
        self.assertEqual(client.post("/auth/register", json=credentials, headers=ORIGIN).status_code, 201)
        self.assertEqual(client.post("/auth/login", json=credentials, headers=ORIGIN).status_code, 200)

    def save_profile(self, client):
        return client.put("/api/profile", json={
            "age": 30, "height_cm": 175, "weight_kg": 70, "timezone": "UTC",
        }, headers=ORIGIN)

    def test_profile_first_empty_and_saved_history_edit_payload(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as first, \
                TestClient(create_app(), base_url="http://127.0.0.1") as second:
            self.sign_in(first)
            self.sign_in(second)
            self.assertEqual(first.get("/workout-log", follow_redirects=False).headers["location"], "/profile")
            self.assertEqual(self.save_profile(first).status_code, 200)
            self.assertEqual(self.save_profile(second).status_code, 200)
            empty = first.get("/workout-log")
            self.assertEqual(empty.status_code, 200)
            self.assertIn("No workout logs yet.", empty.text)
            self.assertIn("These are user-reported values", empty.text)
            self.assertIn('max="' + datetime.now(timezone.utc).date().isoformat() + '"', empty.text)
            payload = {
                "local_date": datetime.now(timezone.utc).date().isoformat(),
                "exercise_id": "exercise-plank",
                "sets": [{"repetitions": None, "hold_seconds": 30}],
            }
            saved_log = first.put("/api/workout-logs", json=payload, headers=ORIGIN)
            self.assertEqual(saved_log.status_code, 200, saved_log.text)
            saved = first.get("/workout-log?saved=1&user_id=forged")
            self.assertIn("Workout log saved.", saved.text)
            self.assertIn("Plank", saved.text)
            self.assertIn("30 seconds", saved.text)
            self.assertIn("data-record=", saved.text)
            self.assertIn("exercise-plank", saved.text)
            self.assertNotIn("No workout logs yet.", saved.text)
            other = second.get("/workout-log?saved=1&user_id=forged")
            self.assertIn("No workout logs yet.", other.text)
            self.assertNotIn("30 seconds", other.text)


if __name__ == "__main__":
    unittest.main()
