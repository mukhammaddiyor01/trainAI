"""Private weekly workout review renders only the current owner's observations."""

from datetime import datetime, timezone
import os
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import create_app
from backend.workout_reviews import WorkoutReviewLimitExceeded
import test_accounts_database as database_tests

PATH = "/workout-review"
HEADERS = {"origin": "http://127.0.0.1"}


class WorkoutReviewPageGuardTests(unittest.TestCase):
    def test_anonymous_and_styles(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            response = client.get(PATH, follow_redirects=False)
            self.assertEqual((response.status_code, response.headers["location"]), (303, "/login"))
            self.assertEqual(client.get("/static/css/workout-review.css").status_code, 200)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL required")
class WorkoutReviewPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def sign_in(self, client):
        credentials = {"username": "workout_page_" + uuid4().hex[:12], "password": "synthetic review password"}
        self.assertEqual(client.post("/auth/register", json=credentials, headers=HEADERS).status_code, 201)
        self.assertEqual(client.post("/auth/login", json=credentials, headers=HEADERS).status_code, 200)

    def profile(self, client):
        self.assertEqual(client.put("/api/profile", json={"age": 30, "height_cm": 175,
            "weight_kg": 70, "timezone": "UTC"}, headers=HEADERS).status_code, 200)

    def test_profile_empty_and_private_observations(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as first, \
                TestClient(create_app(), base_url="http://127.0.0.1") as second:
            for client in (first, second):
                self.sign_in(client)
                self.assertEqual(client.get(PATH, follow_redirects=False).headers["location"], "/profile")
                self.profile(client)
            self.assertIn("No workout sets recorded this week.", first.get(PATH).text)
            self.assertIn("No workout experience reports recorded this week.", first.get(PATH).text)
            day = datetime.now(timezone.utc).date().isoformat()
            self.assertEqual(first.put("/api/workout-logs", json={"local_date": day,
                "exercise_id": "exercise-plank", "sets": [{"repetitions": None, "hold_seconds": 30}]},
                headers=HEADERS).status_code, 200)
            self.assertEqual(first.put("/api/workout-experiences", json={"local_date": day,
                "difficulty": "hard", "fatigue": "unsure"}, headers=HEADERS).status_code, 200)
            page = first.get(PATH)
            self.assertEqual(page.headers["cache-control"], "no-store")
            self.assertIn("30 seconds held", page.text)
            self.assertIn("Plank", page.text)
            self.assertIn("Unsure", page.text)
            self.assertNotIn("30 seconds held", second.get(PATH + "?user_id=forged").text)
            self.assertIn('href="/workout-review"', first.get("/account").text)

    def test_error_states(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.sign_in(client)
            with patch("backend.account_pages.read_workout_review", side_effect=WorkoutReviewLimitExceeded()):
                response = client.get(PATH)
                self.assertEqual(response.status_code, 409)
                self.assertIn("No partial totals", response.text)
            with patch("backend.account_pages.read_workout_review", side_effect=ValueError("private data")):
                response = client.get(PATH)
                self.assertEqual(response.status_code, 503)
                self.assertNotIn("private data", response.text)
