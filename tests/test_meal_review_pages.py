from datetime import datetime, timezone
import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient
from backend.main import create_app
import test_accounts_database as database_tests


class MealReviewPageGuardTests(unittest.TestCase):
    def test_anonymous(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(client.get("/meal-review", follow_redirects=False).headers["location"], "/login")


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL required")
class MealReviewPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def test_profile_empty_and_private_summary(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            headers = {"origin": "http://127.0.0.1"}
            credentials = {"username": "review_page_" + uuid4().hex[:12], "password": "synthetic review password"}
            self.assertEqual(client.post("/auth/register", json=credentials, headers=headers).status_code, 201)
            self.assertEqual(client.post("/auth/login", json=credentials, headers=headers).status_code, 200)
            self.assertEqual(client.get("/meal-review", follow_redirects=False).headers["location"], "/profile")
            self.assertEqual(client.put("/api/profile", json={"age": 30, "height_cm": 175,
                "weight_kg": 70, "timezone": "UTC"}, headers=headers).status_code, 200)
            self.assertIn("No meals recorded this week.", client.get("/meal-review").text)
            payload = {"local_date": datetime.now(timezone.utc).date().isoformat(), "local_time": "12:00",
                       "portions": [{"food_id": "food-fdc-173944", "grams": 100}]}
            self.assertEqual(client.post("/api/meal-logs", json=payload, headers=headers).status_code, 201)
            page = client.get("/meal-review?user_id=forged")
            self.assertIn("89.0 kcal", page.text)
            self.assertEqual(page.headers["cache-control"], "no-store")
