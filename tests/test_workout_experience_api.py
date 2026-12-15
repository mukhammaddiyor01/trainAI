"""Workout-day API guards, strict validation, and owner isolation."""

from datetime import datetime, timezone
import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import create_app
import test_accounts_database as database_tests


PATH = "/api/workout-experiences"
HEADERS = {"origin": "http://127.0.0.1"}


class WorkoutExperienceGuardTests(unittest.TestCase):
    def test_anonymous_reads_and_writes_and_origin(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(client.get(PATH).status_code, 401)
            self.assertEqual(client.put(PATH, json={"local_date": "2026-12-15", "difficulty": "easy"},
                                        headers=HEADERS).status_code, 401)
            self.assertEqual(client.put(PATH, json={}).status_code, 403)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class WorkoutExperienceApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def sign_in(self, client):
        credentials = {"username": "experience_api_" + uuid4().hex[:12], "password": "synthetic experience password"}
        self.assertEqual(client.post("/auth/register", json=credentials, headers=HEADERS).status_code, 201)
        self.assertEqual(client.post("/auth/login", json=credentials, headers=HEADERS).status_code, 200)

    def profile(self, client):
        self.assertEqual(client.put("/api/profile", json={
            "age": 30, "height_cm": 175, "weight_kg": 70, "timezone": "UTC",
        }, headers=HEADERS).status_code, 200)

    def test_owner_isolation_profile_first_and_complete_correction(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as first, TestClient(create_app(), base_url="http://127.0.0.1") as second:
            self.sign_in(first)
            self.sign_in(second)
            payload = {"local_date": datetime.now(timezone.utc).date().isoformat(), "difficulty": "hard", "fatigue": "high"}
            self.assertEqual(first.get(PATH).json(), {"items": []})
            self.assertEqual(first.put(PATH, json=payload, headers=HEADERS).status_code, 409)
            self.profile(first)
            self.profile(second)
            self.assertEqual(first.put(PATH, json=payload, headers=HEADERS).json(), payload)
            correction = {"local_date": payload["local_date"], "fatigue": "unsure"}
            expected = {**correction, "difficulty": None}
            self.assertEqual(first.put(PATH, json=correction, headers=HEADERS).json(), expected)
            response = first.get(PATH)
            self.assertEqual(response.json(), {"items": [expected]})
            self.assertEqual(response.headers["cache-control"], "no-store")
            self.assertEqual(second.get(PATH).json(), {"items": []})
            self.assertEqual(first.get("/api/profile").json()["weight_kg"], 70)

    def test_strict_origin_body_query_and_invalid_update_preservation(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.sign_in(client)
            self.profile(client)
            good = {"local_date": datetime.now(timezone.utc).date().isoformat(), "difficulty": "moderate", "fatigue": None}
            self.assertEqual(client.put(PATH, json=good, headers=HEADERS).status_code, 200)
            for headers in ({}, {"origin": "http://evil.example"}):
                self.assertEqual(client.put(PATH, json=good, headers=headers).status_code, 403)
            for bad in ({**good, "user_id": str(uuid4())}, {**good, "local_date": "9999-12-31"},
                        {**good, "local_date": "2026-02-30"}, {**good, "difficulty": True},
                        {**good, "fatigue": "easy"}, {**good, "difficulty": None}):
                with self.subTest(bad=bad):
                    self.assertEqual(client.put(PATH, json=bad, headers=HEADERS).status_code, 422)
            self.assertEqual(client.get(PATH + "?user_id=other").status_code, 422)
            self.assertEqual(client.put(PATH + "?user_id=other", json=good, headers=HEADERS).status_code, 422)
            for body, status in ((b'{"local_date":"2026-12-15","difficulty":"easy","difficulty":"hard"}', 422),
                                 (b"{" + b" " * 2100 + b"}", 413)):
                self.assertEqual(client.put(PATH, content=body,
                                            headers={**HEADERS, "content-type": "application/json"}).status_code, status)
            self.assertEqual(client.get(PATH).json(), {"items": [good]})
            self.assertEqual(client.post("/auth/logout", headers=HEADERS).status_code, 204)
            self.assertEqual(client.get(PATH).status_code, 401)
