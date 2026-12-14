"""Workout-log API enforces session ownership and strict bounded requests."""

from datetime import datetime, timezone
import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import create_app
import test_accounts_database as database_tests


PATH = "/api/workout-logs"
ORIGIN = {"origin": "http://127.0.0.1"}


class WorkoutLogPublicGuardTests(unittest.TestCase):
    def test_anonymous_access_and_local_asset_are_guarded(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(client.get(PATH).status_code, 401)
            self.assertEqual(client.put(PATH, json={"local_date": "2026-12-14"}).status_code, 403)
            page = client.get("/workout-log", follow_redirects=False)
            self.assertEqual((page.status_code, page.headers["location"]), (303, "/login"))
            self.assertEqual(client.get("/static/js/workout-log.js").status_code, 200)
            self.assertEqual(client.get("/static/css/workout-log.css").status_code, 200)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class WorkoutLogApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    @classmethod
    def tearDownClass(cls):
        database_tests.AccountDatabaseTests.tearDownClass()

    def sign_in(self, client):
        credentials = {
            "username": "workout_api_" + uuid4().hex[:14],
            "password": "synthetic workout api password",
        }
        self.assertEqual(client.post("/auth/register", json=credentials, headers=ORIGIN).status_code, 201)
        self.assertEqual(client.post("/auth/login", json=credentials, headers=ORIGIN).status_code, 200)
        return client.put("/api/profile", json={
            "age": 30, "height_cm": 175, "weight_kg": 70, "timezone": "UTC",
        }, headers=ORIGIN)

    def good_payload(self):
        return {
            "local_date": datetime.now(timezone.utc).date().isoformat(),
            "exercise_id": "exercise-bodyweight-squat",
            "sets": [
                {"repetitions": 10, "hold_seconds": None},
                {"repetitions": 8, "hold_seconds": None},
            ],
        }

    def test_profile_first_owner_isolation_correction_and_allowlist(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as first, \
                TestClient(create_app(), base_url="http://127.0.0.1") as second:
            self.assertEqual(self.sign_in(first).status_code, 200)
            self.assertEqual(self.sign_in(second).status_code, 200)
            self.assertEqual(first.get(PATH).json(), {"items": []})
            payload = self.good_payload()
            saved = first.put(PATH, json=payload, headers=ORIGIN)
            self.assertEqual(saved.status_code, 200, saved.text)
            self.assertEqual(saved.json(), payload)
            self.assertEqual(first.get(PATH).json(), {"items": [payload]})
            self.assertEqual(second.get(PATH).json(), {"items": []})
            correction = {**payload, "sets": [{"repetitions": 7, "hold_seconds": None}]}
            self.assertEqual(first.put(PATH, json=correction, headers=ORIGIN).json(), correction)
            self.assertEqual(first.get(PATH).json(), {"items": [correction]})
            self.assertEqual(first.get(PATH).json().keys(), {"items"})

    def test_strict_origin_query_and_invalid_updates_preserve_saved_log(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(self.sign_in(client).status_code, 200)
            good = self.good_payload()
            initial = client.put(PATH, json=good, headers=ORIGIN)
            self.assertEqual(initial.status_code, 200, initial.text)
            self.assertEqual(client.put(PATH, json=good).status_code, 403)
            self.assertEqual(client.put(PATH, json=good, headers={"origin": "http://evil.example"}).status_code, 403)
            invalid_bodies = (
                {**good, "user_id": str(uuid4())},
                {**good, "exercise_id": "not-in-catalog"},
                {**good, "local_date": "9999-12-31"},
                {**good, "sets": [{"repetitions": "10", "hold_seconds": None}]},
                {**good, "sets": [{"repetitions": 0, "hold_seconds": None}]},
                {**good, "sets": [{"repetitions": 10, "hold_seconds": 10}]},
                {**good, "sets": []},
                {**good, "sets": [{"repetitions": 10, "hold_seconds": None, "user_id": "x"}]},
            )
            for body in invalid_bodies:
                with self.subTest(body=body):
                    self.assertEqual(client.put(PATH, json=body, headers=ORIGIN).status_code, 422)
            self.assertEqual(client.put(PATH + "?user_id=other", json=good, headers=ORIGIN).status_code, 422)
            self.assertEqual(client.get(PATH + "?user_id=other").status_code, 422)
            json_headers = ORIGIN | {"content-type": "application/json"}
            duplicate = b'{"local_date":"' + good["local_date"].encode() + b'","exercise_id":"exercise-bodyweight-squat","sets":[],"sets":[]}'
            self.assertEqual(client.put(PATH, content=duplicate, headers=json_headers).status_code, 422)
            self.assertEqual(client.put(PATH, content=b"{" + b" " * 2100 + b"}", headers=json_headers).status_code, 413)
            self.assertEqual(client.get(PATH).json(), {"items": [good]})


if __name__ == "__main__":
    unittest.main()
