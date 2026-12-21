"""Weekly coverage keeps missing dates and independent reports distinct."""

from datetime import date, datetime, timedelta, timezone
import os
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import create_app
from backend.services.weight_entries import WeightEntryDetails
from backend.services.weekly_evidence import DateCoverage, summarize_weekly_evidence
import test_accounts_database as database_tests

PATH = "/api/weekly-evidence"
HEADERS = {"origin": "http://127.0.0.1"}


class WeeklyEvidenceTests(unittest.TestCase):
    def test_coverage_and_observed_change(self):
        monday = date(2026, 12, 14)
        today = monday + timedelta(days=2)
        result = summarize_weekly_evidence(today, (WeightEntryDetails(today, 71.0),
            WeightEntryDetails(monday, 70.0)), (monday,), (), (today,), (monday, today))
        self.assertEqual(result.elapsed_dates, 3)
        self.assertEqual(result.weight, DateCoverage(2, 1))
        self.assertEqual(result.workout, DateCoverage(0, 3))
        self.assertEqual(result.experience, DateCoverage(1, 2))
        self.assertEqual(result.observed_weight_change_kg, 1.0)
        self.assertIsNone(summarize_weekly_evidence(today, (), (), (), (), ()).observed_weight_change_kg)
        self.assertIsNone(summarize_weekly_evidence(today, (WeightEntryDetails(today, 70.0),),
                                                   (), (), (), ()).observed_weight_change_kg)

    def test_invalid_dates_and_duplicates(self):
        today = date(2026, 12, 16)
        for days in ((today, today), (today + timedelta(days=1),), (today - timedelta(days=3),), ("2026-12-16",)):
            with self.assertRaises(ValueError):
                summarize_weekly_evidence(today, (), days, (), (), ())
        with self.assertRaises(ValueError):
            summarize_weekly_evidence(today, (WeightEntryDetails(today, 70.0),) * 2, (), (), (), ())

    def test_anonymous_guards(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(client.get(PATH).status_code, 401)
            self.assertEqual(client.get("/weekly-review", follow_redirects=False).headers["location"], "/login")


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL required")
class WeeklyEvidenceDatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def prepare(self, client):
        credentials = {"username": "weekly_" + uuid4().hex[:12], "password": "synthetic review password"}
        self.assertEqual(client.post("/auth/register", json=credentials, headers=HEADERS).status_code, 201)
        self.assertEqual(client.post("/auth/login", json=credentials, headers=HEADERS).status_code, 200)
        self.assertEqual(client.get(PATH).status_code, 404)
        self.assertEqual(client.get("/weekly-review", follow_redirects=False).headers["location"], "/profile")
        self.assertEqual(client.put("/api/profile", json={"age": 30, "height_cm": 175,
            "weight_kg": 70, "timezone": "UTC"}, headers=HEADERS).status_code, 200)

    def test_owner_scoped_coverage_and_page(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as first, \
                TestClient(create_app(), base_url="http://127.0.0.1") as second:
            for client in (first, second):
                self.prepare(client)
            day = datetime.now(timezone.utc).date().isoformat()
            for path, payload in (("/api/weight-entries", {"local_date": day, "weight_kg": 72.0}),
                                  ("/api/sleep-entries", {"local_date": day, "sleep_minutes": 0}),
                                  ("/api/workout-experiences", {"local_date": day, "difficulty": "unsure"}),
                                  ("/api/workout-logs", {"local_date": day, "exercise_id": "exercise-plank",
                                      "sets": [{"repetitions": None, "hold_seconds": 30},
                                               {"repetitions": None, "hold_seconds": 20}]})):
                response = first.put(path, json=payload, headers=HEADERS)
                self.assertEqual(response.status_code, 200, response.text)
            for local_time in ("12:30", "18:30"):
                response = first.post("/api/meal-logs", json={"local_date": day, "local_time": local_time,
                    "portions": [{"food_id": "food-fdc-173944", "grams": 100}]}, headers=HEADERS)
                self.assertEqual(response.status_code, 201, response.text)
            response = first.get(PATH)
            self.assertEqual(response.status_code, 200, response.text)
            data = response.json()
            self.assertEqual(data["weight"]["recorded_dates"], 1)
            self.assertEqual(data["sleep"]["recorded_dates"], 1)
            self.assertEqual(data["experience"]["recorded_dates"], 1)
            self.assertEqual(data["workout"]["recorded_dates"], 1)
            self.assertEqual(data["meal"]["recorded_dates"], 1)
            self.assertEqual(first.get("/api/sleep-review").json()["average_minutes"], 0)
            self.assertIsNone(data["observed_weight_change_kg"])
            self.assertEqual(second.get(PATH).json()["weight"]["recorded_dates"], 0)
            self.assertEqual(first.get(PATH + "?user_id=other").status_code, 422)
            self.assertEqual(response.headers["cache-control"], "no-store")
            self.assertIn("Workout experience", first.get("/weekly-review").text)
            with patch("backend.weekly_evidence_routes.read_weekly_evidence", side_effect=ValueError("private")):
                failed = first.get(PATH)
                self.assertEqual(failed.status_code, 503)
                self.assertNotIn("private", failed.text)
