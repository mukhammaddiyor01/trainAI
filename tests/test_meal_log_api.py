from datetime import datetime, timezone
import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient
from backend.main import create_app
import test_accounts_database as database_tests

HEADERS = {"origin": "http://127.0.0.1"}
PATH = "/api/meal-logs"


class MealGuardTests(unittest.TestCase):
    def test_anonymous(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(client.get(PATH).status_code, 401)
            self.assertEqual(client.post(PATH, json={}, headers=HEADERS).status_code, 401)
            self.assertEqual(client.post(PATH, json={}).status_code, 403)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL required")
class MealApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def sign_in(self, client):
        credentials = {"username": "meal_api_" + uuid4().hex[:12], "password": "synthetic meal password"}
        self.assertEqual(client.post("/auth/register", json=credentials, headers=HEADERS).status_code, 201)
        self.assertEqual(client.post("/auth/login", json=credentials, headers=HEADERS).status_code, 200)
        self.assertEqual(client.put("/api/profile", json={"age": 30, "height_cm": 175,
            "weight_kg": 70, "timezone": "UTC"}, headers=HEADERS).status_code, 200)

    def test_create_correct_isolation_and_validation(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as first, TestClient(create_app(), base_url="http://127.0.0.1") as second:
            self.sign_in(first)
            self.sign_in(second)
            payload = {"local_date": datetime.now(timezone.utc).date().isoformat(), "local_time": "12:30",
                       "portions": [{"food_id": "food-fdc-173944", "grams": 100}]}
            response = first.post(PATH, json=payload, headers=HEADERS)
            self.assertEqual(response.status_code, 201, response.text)
            meal = response.json()
            self.assertEqual(meal["energy_kcal"], 89)
            path = PATH + "/" + meal["id"]
            self.assertEqual(second.put(path, json=payload, headers=HEADERS).status_code, 404)
            self.assertEqual(second.get(PATH).json(), {"items": []})
            self.assertEqual(first.put(path, json=payload).status_code, 403)
            for bad in ({**payload, "user_id": str(uuid4())}, {**payload, "local_time": "25:00"},
                        {**payload, "portions": []}, {**payload, "portions": [{"food_id": "food-fdc-0", "grams": 1}]},
                        {**payload, "portions": [{"food_id": "food-fdc-173944", "grams": True}]}):
                self.assertEqual(first.put(path, json=bad, headers=HEADERS).status_code, 422)
            self.assertEqual(first.get(PATH + "?user_id=other").status_code, 422)
            self.assertEqual(first.get(PATH).json()["items"], [meal])
            corrected = first.put(path, json={**payload, "portions": [{"food_id": "food-fdc-173944", "grams": 200}]}, headers=HEADERS)
            self.assertEqual(corrected.status_code, 200)
            self.assertEqual(corrected.json()["energy_kcal"], 178)
