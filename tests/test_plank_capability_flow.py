"""Private plank-capability API and page preserve owner boundaries."""

import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import create_app
import test_accounts_database as database_tests


PATH = "/api/plank-capability"
ORIGIN = {"origin": "http://127.0.0.1"}


class PlankCapabilityPublicGuardTests(unittest.TestCase):
    def test_anonymous_access_and_cross_origin_write_are_rejected(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(client.get(PATH).status_code, 401)
            self.assertEqual(client.put(PATH, json={"answer": "unsure"}).status_code, 403)
            self.assertEqual(client.put(PATH, json={"answer": "unsure"}, headers=ORIGIN).status_code, 401)
            page = client.get("/plank-capability", follow_redirects=False)
            self.assertEqual((page.status_code, page.headers["location"]), (303, "/login"))


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class PlankCapabilityFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def sign_in(self, client):
        credentials = {"username": "plank_" + uuid4().hex[:16], "password": "synthetic plank password"}
        self.assertEqual(client.post("/auth/register", json=credentials, headers=ORIGIN).status_code, 201)
        self.assertEqual(client.post("/auth/login", json=credentials, headers=ORIGIN).status_code, 200)
        return client.get("/auth/me").json()["user_id"]

    def save_profile(self, client):
        return client.put("/api/profile", json={
            "age": 30, "height_cm": 175, "weight_kg": 70, "timezone": "UTC",
        }, headers=ORIGIN)

    def test_profile_first_strict_input_and_owner_isolation(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as first, \
                TestClient(create_app(), base_url="http://127.0.0.1") as second:
            first_id, second_id = self.sign_in(first), self.sign_in(second)
            self.assertNotEqual(first_id, second_id)
            self.assertEqual(first.get(PATH).status_code, 404)
            self.assertEqual(first.put(PATH, json={"answer": "unsure"}, headers=ORIGIN).status_code, 409)
            self.assertEqual(first.get("/plank-capability", follow_redirects=False).headers["location"], "/profile")
            self.assertEqual(self.save_profile(first).status_code, 200)
            self.assertEqual(self.save_profile(second).status_code, 200)

            answers = ("can_hold_with_control", "cannot_hold", "pain_or_discomfort", "unsure")
            for answer in answers:
                response = first.put(PATH, json={"answer": answer}, headers=ORIGIN)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), {"answer": answer})
                self.assertEqual(first.get(PATH).json(), {"answer": answer})
                self.assertEqual(second.get(PATH).status_code, 404)

            page = first.get("/plank-capability")
            self.assertEqual(page.status_code, 200)
            self.assertIn('value="unsure" checked', page.text)
            self.assertEqual(second.put(PATH, json={"answer": "cannot_hold"}, headers=ORIGIN).json(),
                             {"answer": "cannot_hold"})
            self.assertEqual(first.get(PATH, params={"user_id": second_id}).json(), {"answer": "unsure"})
            self.assertEqual(first.get("/plank-capability", params={"user_id": second_id}).status_code, 200)
            first.post("/auth/logout", headers=ORIGIN)
            self.assertEqual(first.get(PATH).status_code, 401)

    def test_invalid_duplicate_oversized_and_query_inputs_do_not_replace_saved_answer(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.sign_in(client)
            self.save_profile(client)
            self.assertEqual(client.put(PATH, json={"answer": "unsure"}, headers=ORIGIN).status_code, 200)
            for body in ({}, {"answer": None}, {"answer": 1}, {"answer": "yes"},
                         {"answer": "unsure", "user_id": str(uuid4())}):
                with self.subTest(body=body):
                    self.assertEqual(client.put(PATH, json=body, headers=ORIGIN).status_code, 422)
                    self.assertEqual(client.get(PATH).json(), {"answer": "unsure"})
            json_headers = ORIGIN | {"content-type": "application/json"}
            duplicate = b'{"answer":"unsure","answer":"cannot_hold"}'
            self.assertEqual(client.put(PATH, content=duplicate, headers=json_headers).status_code, 422)
            self.assertEqual(client.put(PATH, content=b" " * 2049, headers=json_headers).status_code, 413)
            self.assertEqual(client.put(PATH + "?user_id=" + str(uuid4()),
                                        json={"answer": "cannot_hold"}, headers=ORIGIN).status_code, 422)
            self.assertEqual(client.get(PATH).json(), {"answer": "unsure"})

