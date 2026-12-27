"""Weekly plan API guards and owner isolation."""

from dataclasses import asdict
import json
import os
import unittest
from uuid import UUID, uuid4
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import create_app
from backend.weekly_plan_routes import MAX_DRAFT_BYTES
import test_weekly_plan_storage as storage_tests
import test_accounts_database as database_tests


class WeeklyPlanGuardTests(unittest.TestCase):
    def test_anonymous_origin_and_query_guards(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            self.assertEqual(client.get("/api/weekly-plans/versions").status_code, 401)
            self.assertEqual(client.get("/api/weekly-plans/versions?user_id=other").status_code, 422)
            self.assertEqual(client.post("/api/weekly-plans/proposals", json={}).status_code, 403)
            self.assertEqual(client.post(f"/api/weekly-plans/proposals/{uuid4()}/approve",
                                         json={"confirm": True},
                                         headers={"origin": "http://127.0.0.1"}).status_code, 401)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class WeeklyPlanApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    def sign_in(self, client):
        headers = {"origin": "http://127.0.0.1"}
        credentials = {"username": "weekly_api_" + uuid4().hex[:12], "password": "synthetic weekly password"}
        response = client.post("/auth/register", json=credentials, headers=headers)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(client.post("/auth/login", json=credentials, headers=headers).status_code, 200)
        return UUID(response.json()["user_id"]), headers

    def seed(self, owner):
        from backend.calorie_proposals import create_calorie_proposal
        from backend.calorie_targets import approve_calorie_proposal
        from backend.energy_preferences import save_energy_preferences
        from backend.food_preferences import save_food_preferences
        from backend.goals import save_goal
        from backend.movement_limitations import save_movement_limitations
        from backend.profiles import save_profile
        from backend.services.energy_preferences import validate_energy_preferences
        from backend.services.food_preferences import validate_food_preferences
        from backend.services.movement_limitations import validate_movement_limitations
        from backend.services.profiles import validate_profile
        from backend.services.training_preferences import validate_training_preferences
        from backend.training_preferences import save_training_preferences

        save_profile(owner, validate_profile(30, 175, 70, "UTC"))
        save_goal(owner, "maintain", None)
        save_energy_preferences(owner, validate_energy_preferences("male", "active", "general_adult"))
        save_training_preferences(owner, validate_training_preferences("beginner", "mostly_seated", (), (1, 3), 30))
        save_food_preferences(owner, validate_food_preferences("mixed", "none_reported", (), "standard", 20, ("08:00",)))
        save_movement_limitations(owner, validate_movement_limitations("none_reported"))
        approve_calorie_proposal(owner, create_calorie_proposal(owner, 0).id)

    def draft(self):
        days = storage_tests.WeeklyPlanStorageTests.days(self)
        return {"days": json.loads(json.dumps([asdict(day) for day in days])), "reasons": []}

    def test_live_catalog_rejects_creation_and_strict_inputs(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            owner, headers = self.sign_in(client)
            self.seed(owner)
            draft = self.draft()
            self.assertEqual(client.post("/api/weekly-plans/proposals", json=draft, headers=headers).status_code, 409)
            self.assertEqual(client.post("/api/weekly-plans/proposals", json=draft | {"user_id": str(owner)},
                                         headers=headers).status_code, 422)
            self.assertEqual(client.post("/api/weekly-plans/proposals", content=b" " * (MAX_DRAFT_BYTES + 1),
                                         headers=headers | {"content-type": "application/json"}).status_code, 413)
            self.assertEqual(client.post("/api/weekly-plans/proposals", content=b'{"days":[],"days":[]}',
                                         headers=headers | {"content-type": "application/json"}).status_code, 422)
            self.assertEqual(client.get("/api/weekly-plans/versions").json(), {"items": []})

    @patch("backend.weekly_plans.review_plan_readiness", side_effect=storage_tests.simulated_ready)
    def test_private_reads_and_explicit_approval(self, _review):
        with TestClient(create_app(), base_url="http://127.0.0.1") as first, TestClient(
                create_app(), base_url="http://127.0.0.1") as second:
            owner, headers = self.sign_in(first)
            self.sign_in(second)
            self.seed(owner)
            created = first.post("/api/weekly-plans/proposals", json=self.draft(), headers=headers)
            self.assertEqual(created.status_code, 201, created.text)
            proposal_id = created.json()["proposal_id"]
            path = f"/api/weekly-plans/proposals/{proposal_id}"
            self.assertEqual(second.get(path).status_code, 404)
            self.assertEqual(second.get(path + "/days/1").status_code, 404)
            self.assertEqual(first.get(path + "/days/8").status_code, 422)
            self.assertEqual(first.get(path + "/days/1").json()["day"]["weekday"], 1)
            self.assertEqual(second.post(path + "/approve", json={"confirm": True}, headers=headers).status_code, 404)
            self.assertEqual(first.post(path + "/approve", json={"confirm": 1}, headers=headers).status_code, 422)
            self.assertEqual(first.post(path + "/approve", json={"confirm": True},
                                        headers={"origin": "http://example.com"}).status_code, 403)
            approved = first.post(path + "/approve", json={"confirm": True}, headers=headers)
            self.assertEqual(approved.status_code, 200, approved.text)
            version = approved.json()
            self.assertEqual(first.post(path + "/approve", json={"confirm": True}, headers=headers).json(), version)
            self.assertEqual(first.get("/api/weekly-plans/versions/active").json(), version)
            self.assertEqual(second.get("/api/weekly-plans/versions/active").status_code, 404)
            version_path = "/api/weekly-plans/versions/" + version["version_id"]
            self.assertEqual(first.get(version_path + "/days/3").json()["day"]["weekday"], 3)
            self.assertEqual(second.get(version_path + "/days/3").status_code, 404)
