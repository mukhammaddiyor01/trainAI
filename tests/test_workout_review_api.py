"""Weekly workout review exposes only the signed-in owner's observations."""

from datetime import datetime, timezone
import os
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import create_app
from backend.workout_reviews import WorkoutReviewLimitExceeded
import test_accounts_database as database_tests

PATH = "/api/workout-review"
HEADERS = {"origin": "http://127.0.0.1"}


class WorkoutReviewGuardTests(unittest.TestCase):
    def test_anonymous(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(client.get(PATH).status_code, 401)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL required")
class WorkoutReviewApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def sign_in(self, client):
        credentials = {"username": "workout_review_" + uuid4().hex[:12], "password": "synthetic review password"}
        self.assertEqual(client.post("/auth/register", json=credentials, headers=HEADERS).status_code, 201)
        self.assertEqual(client.post("/auth/login", json=credentials, headers=HEADERS).status_code, 200)

    def profile(self, client):
        self.assertEqual(client.put("/api/profile", json={"age": 30, "height_cm": 175,
            "weight_kg": 70, "timezone": "UTC"}, headers=HEADERS).status_code, 200)

    def test_profile_first_owner_only_and_allowlisted_response(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as first, \
                TestClient(create_app(), base_url="http://127.0.0.1") as second:
            for client in (first, second):
                self.sign_in(client)
                self.assertEqual(client.get(PATH).status_code, 404)
                self.profile(client)
            day = datetime.now(timezone.utc).date().isoformat()
            self.assertEqual(first.put("/api/workout-logs", json={"local_date": day,
                "exercise_id": "exercise-plank", "sets": [{"repetitions": None, "hold_seconds": 30}]},
                headers=HEADERS).status_code, 200)
            self.assertEqual(first.put("/api/workout-experiences", json={"local_date": day,
                "difficulty": "hard", "fatigue": None}, headers=HEADERS).status_code, 200)
            response = first.get(PATH)
            self.assertEqual(response.status_code, 200, response.text)
            data = response.json()
            self.assertEqual(set(data), {"week_start", "week_end", "workout_dates", "exercise_records",
                "completed_sets", "exercises", "experience_dates", "difficulty_counts", "fatigue_counts",
                "omitted_difficulty", "omitted_fatigue"})
            self.assertEqual(data["exercises"], [{"exercise_id": "exercise-plank", "recorded_dates": 1,
                "completed_sets": 1, "repetitions": None, "hold_seconds": 30}])
            self.assertEqual(data["difficulty_counts"]["hard"], 1)
            self.assertEqual(data["omitted_fatigue"], 1)
            self.assertEqual(response.headers["cache-control"], "no-store")
            self.assertEqual(second.get(PATH).json()["workout_dates"], 0)
            self.assertEqual(first.get(PATH + "?user_id=other").status_code, 422)
            self.assertEqual(first.post(PATH).status_code, 405)

    def test_storage_errors_are_bounded_and_redacted(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.sign_in(client)
            with patch("backend.workout_review_routes.read_workout_review", side_effect=WorkoutReviewLimitExceeded()):
                self.assertEqual(client.get(PATH).status_code, 409)
            with patch("backend.workout_review_routes.read_workout_review", side_effect=ValueError("private data")):
                response = client.get(PATH)
                self.assertEqual(response.status_code, 503)
                self.assertNotIn("private data", response.text)
