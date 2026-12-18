from datetime import datetime, timezone
import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient
from backend.main import create_app
import test_accounts_database as database_tests

PATH = "/api/meal-review"
HEADERS = {"origin": "http://127.0.0.1"}


class MealReviewGuardTests(unittest.TestCase):
    def test_anonymous(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(client.get(PATH).status_code, 401)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL required")
class MealReviewApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def sign_in(self, client):
        credentials = {"username": "meal_review_" + uuid4().hex[:12], "password": "synthetic review password"}
        self.assertEqual(client.post("/auth/register", json=credentials, headers=HEADERS).status_code, 201)
        self.assertEqual(client.post("/auth/login", json=credentials, headers=HEADERS).status_code, 200)

    def test_profile_first_and_owner_only_summary(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as first, TestClient(create_app(), base_url="http://127.0.0.1") as second:
            for client in (first, second):
                self.sign_in(client)
                self.assertEqual(client.get(PATH).status_code, 404)
                self.assertEqual(client.put("/api/profile", json={"age": 30, "height_cm": 175,
                    "weight_kg": 70, "timezone": "UTC"}, headers=HEADERS).status_code, 200)
            payload = {"local_date": datetime.now(timezone.utc).date().isoformat(), "local_time": "12:00",
                       "portions": [{"food_id": "food-fdc-173944", "grams": 100}]}
            self.assertEqual(first.post("/api/meal-logs", json=payload, headers=HEADERS).status_code, 201)
            response = first.get(PATH)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["energy_kcal"], 89)
            self.assertEqual(response.headers["cache-control"], "no-store")
            self.assertIsNone(second.get(PATH).json()["energy_kcal"])
            self.assertEqual(first.get(PATH + "?user_id=other").status_code, 422)
            self.assertIsNone(response.json()["energy_comparison"])
            self.assertEqual(first.put("/api/goal", json={"direction": "gain", "target_weight_kg": 75}, headers=HEADERS).status_code, 200)
            self.assertEqual(first.put("/api/energy-preferences", json={"equation_sex": "male",
                "activity_category": "inactive", "context": "general_adult"}, headers=HEADERS).status_code, 200)
            proposal = first.post("/api/calorie-proposals", json={"adjustment_kcal": 100}, headers=HEADERS).json()
            self.assertEqual(first.post(f"/api/calorie-proposals/{proposal['proposal_id']}/approve",
                json={"confirm": True}, headers=HEADERS).status_code, 200)
            comparison = first.get(PATH).json()["energy_comparison"]
            self.assertEqual(comparison["target_version"], 1)
            self.assertEqual(comparison["recorded_average_kcal"], 89)
            self.assertAlmostEqual(comparison["difference_kcal"], 89 - comparison["current_target_kcal"])
            self.assertIsNone(second.get(PATH).json()["energy_comparison"])
            self.assertIn("Current target reference", client_page := first.get("/meal-review").text)
            self.assertIn("Recorded energy per recorded date: 89.0 kcal", client_page)
