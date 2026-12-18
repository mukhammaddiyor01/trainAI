from datetime import datetime, timezone
import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient
from backend.main import create_app
import test_accounts_database as database_tests


class MealPageGuardTests(unittest.TestCase):
    def test_anonymous_and_script(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(client.get("/meal-log", follow_redirects=False).headers["location"], "/login")
            self.assertEqual(client.get("/static/js/meal-log.js").status_code, 200)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL required")
class MealPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def test_profile_first_and_saved_meal(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            headers = {"origin": "http://127.0.0.1"}
            credentials = {"username": "meal_page_" + uuid4().hex[:12], "password": "synthetic meal password"}
            self.assertEqual(client.post("/auth/register", json=credentials, headers=headers).status_code, 201)
            self.assertEqual(client.post("/auth/login", json=credentials, headers=headers).status_code, 200)
            self.assertEqual(client.get("/meal-log", follow_redirects=False).headers["location"], "/profile")
            self.assertEqual(client.put("/api/profile", json={"age": 30, "height_cm": 175,
                "weight_kg": 70, "timezone": "UTC"}, headers=headers).status_code, 200)
            self.assertIn("No meals recorded yet.", client.get("/meal-log").text)
            payload = {"local_date": datetime.now(timezone.utc).date().isoformat(), "local_time": "12:30",
                       "portions": [{"food_id": "food-fdc-173944", "grams": 150}]}
            self.assertEqual(client.post("/api/meal-logs", json=payload, headers=headers).status_code, 201)
            page = client.get("/meal-log?saved=1")
            self.assertIn('class="edit-meal"', page.text)
            self.assertIn("Meal saved.", page.text)
            self.assertIn('"grams": 150', page.text)
