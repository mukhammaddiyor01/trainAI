"""Private workout experience form and owner-scoped correction history."""

from datetime import datetime, timezone
import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient
from backend.main import create_app
import test_accounts_database as database_tests


class ExperiencePageGuardTests(unittest.TestCase):
    def test_anonymous_and_assets(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(client.get("/workout-experiences", follow_redirects=False).headers["location"], "/login")
            for asset in ("css/workout-experiences.css", "js/workout-experiences.js"):
                self.assertEqual(client.get("/static/" + asset).status_code, 200)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class ExperiencePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def sign_in(self, client):
        headers = {"origin": "http://127.0.0.1"}
        credentials = {"username": "experience_page_" + uuid4().hex[:12], "password": "synthetic page password"}
        self.assertEqual(client.post("/auth/register", json=credentials, headers=headers).status_code, 201)
        self.assertEqual(client.post("/auth/login", json=credentials, headers=headers).status_code, 200)
        return headers

    def test_profile_first_saved_history_and_isolation(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as first, TestClient(create_app(), base_url="http://127.0.0.1") as second:
            for client in (first, second):
                headers = self.sign_in(client)
                self.assertEqual(client.get("/workout-experiences", follow_redirects=False).headers["location"], "/profile")
                self.assertEqual(client.put("/api/profile", json={"age": 30, "height_cm": 175,
                    "weight_kg": 70, "timezone": "UTC"}, headers=headers).status_code, 200)
            self.assertIn("No reports yet.", first.get("/workout-experiences").text)
            day = datetime.now(timezone.utc).date().isoformat()
            self.assertEqual(first.put("/api/workout-experiences", json={"local_date": day,
                "difficulty": "hard", "fatigue": "unsure"}, headers=headers).status_code, 200)
            page = first.get("/workout-experiences?saved=1&user_id=forged")
            self.assertIn('data-difficulty="hard"', page.text)
            self.assertIn('data-fatigue="unsure"', page.text)
            self.assertIn("Workout experience saved.", page.text)
            self.assertIn("No reports yet.", second.get("/workout-experiences?user_id=forged").text)
