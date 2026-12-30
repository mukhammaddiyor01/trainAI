"""Read-only weekly draft review with real readiness rules."""

import os
import unittest
from uuid import uuid4
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import create_app
import test_weekly_plan_api as api_tests
import test_weekly_plan_storage as storage_tests


class DraftReviewGuardTests(unittest.TestCase):
    def test_auth_origin_and_bounded_input(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            path = "/api/weekly-plans/draft-review"
            origin = {"origin": "http://127.0.0.1"}
            self.assertEqual(client.get("/weekly-plan/draft", follow_redirects=False).status_code, 303)
            self.assertEqual(client.post(path, json={}).status_code, 403)
            self.assertEqual(client.post(path, json={}, headers=origin).status_code, 401)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class DraftReviewDatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        api_tests.WeeklyPlanApiTests.setUpClass()

    def test_private_editor_renders_catalog_and_local_assets(self):
        helpers = api_tests.WeeklyPlanApiTests()
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            helpers.sign_in(client)
            response = client.get("/weekly-plan/draft")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.headers["cache-control"], "no-store")
            self.assertEqual(response.text.count('class="draft-day auth-panel"'), 7)
            self.assertIn('id="exercise-template"', response.text)
            self.assertIn('id="portion-template"', response.text)
            self.assertIn('/static/js/weekly-draft.js', response.text)
            self.assertEqual(client.get("/static/js/weekly-draft.js").status_code, 200)
            self.assertIn('/weekly-plan/draft', client.get("/weekly-plan").text)

    def test_revision_preview_compares_only_the_owner_active_version(self):
        helpers = api_tests.WeeklyPlanApiTests()
        with TestClient(create_app(), base_url="http://127.0.0.1") as client, TestClient(
                create_app(), base_url="http://127.0.0.1") as other:
            owner, headers = helpers.sign_in(client)
            other_owner, other_headers = helpers.sign_in(other)
            helpers.seed(owner)
            helpers.seed(other_owner)
            days = helpers.draft()["days"]
            with patch("backend.weekly_plans.review_plan_readiness", side_effect=storage_tests.simulated_ready):
                created = client.post("/api/weekly-plans/proposals", json={"days": days, "reasons": []},
                                      headers=headers)
                self.assertEqual(created.status_code, 201, created.text)
                proposal_id = created.json()["proposal_id"]
                approved = client.post(f"/api/weekly-plans/proposals/{proposal_id}/approve",
                                       json={"confirm": True}, headers=headers)
                self.assertEqual(approved.status_code, 200, approved.text)
                version_id = approved.json()["version_id"]
            path = "/api/weekly-plans/draft-review"
            same = client.post(path, json={"days": days}, headers=headers)
            self.assertEqual(same.status_code, 200, same.text)
            self.assertEqual(same.json()["base_version_id"], version_id)
            self.assertEqual(same.json()["required_reasons"], [])
            self.assertEqual(same.json()["change_details"], [])
            self.assertFalse(same.json()["details_truncated"])
            days[0]["meals"][0]["portions"][0]["grams"] = 120.0
            changed = client.post(path, json={"days": days}, headers=headers)
            self.assertEqual(changed.status_code, 200, changed.text)
            self.assertEqual(changed.json()["required_reasons"],
                             [{"weekday": 1, "kind": "meal", "item_id": "08:00"}])
            self.assertEqual(changed.json()["change_details"], [{
                "weekday": 1, "kind": "meal", "item_id": "08:00", "change_type": "updated",
                "before": "1 portions, 100.00 g total", "after": "1 portions, 120.00 g total",
            }])
            foreign = other.post(path, json={"days": days}, headers=other_headers)
            self.assertEqual(foreign.status_code, 200, foreign.text)
            self.assertIsNone(foreign.json()["base_version_id"])
            self.assertEqual(foreign.json()["required_reasons"], [])

    def test_proposal_checks_the_reviewed_base_before_saving(self):
        helpers = api_tests.WeeklyPlanApiTests()
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            owner, headers = helpers.sign_in(client)
            helpers.seed(owner)
            days = helpers.draft()["days"]
            path = "/api/weekly-plans/proposals"
            with patch("backend.weekly_plans.review_plan_readiness", side_effect=storage_tests.simulated_ready):
                initial = client.post(path, json={"days": days, "reasons": [],
                                                 "expected_base_version_id": None}, headers=headers)
                self.assertEqual(initial.status_code, 201, initial.text)
                approved = client.post(path + "/" + initial.json()["proposal_id"] + "/approve",
                                       json={"confirm": True}, headers=headers)
                self.assertEqual(approved.status_code, 200, approved.text)
                version_id = approved.json()["version_id"]
                days[0]["meals"][0]["portions"][0]["grams"] = 120.0
                reasons = [{"weekday": 1, "kind": "meal", "item_id": "08:00",
                            "explanation": "Adjusted the entered portion."}]
                payload = {"days": days, "reasons": reasons}
                for stale in (None, str(uuid4())):
                    response = client.post(path, json=payload | {"expected_base_version_id": stale}, headers=headers)
                    self.assertEqual(response.status_code, 409, response.text)
                saved = client.post(path, json=payload | {"expected_base_version_id": version_id}, headers=headers)
                self.assertEqual(saved.status_code, 201, saved.text)
                self.assertEqual(saved.json()["base_version_id"], version_id)

    def test_review_reports_blockers_without_creating_a_plan(self):
        helpers = api_tests.WeeklyPlanApiTests()
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            owner, headers = helpers.sign_in(client)
            path = "/api/weekly-plans/draft-review"
            days = helpers.draft()["days"]
            self.assertEqual(client.post(path, json={"days": days}, headers=headers).status_code, 409)
            helpers.seed(owner)
            self.assertEqual(client.post(path, json={"days": days, "user_id": str(owner)},
                                         headers=headers).status_code, 422)
            self.assertEqual(client.post(path + "?owner=other", json={"days": days},
                                         headers=headers).status_code, 422)
            invalid = [dict(day) for day in days]
            invalid[0]["weekday"] = invalid[1]["weekday"]
            self.assertEqual(client.post(path, json={"days": invalid}, headers=headers).status_code, 422)
            response = client.post(path, json={"days": days}, headers=headers)
            self.assertEqual(response.status_code, 200, response.text)
            data = response.json()
            self.assertFalse(data["ready_for_proposal"])
            codes = {issue["code"] for issue in data["issues"]}
            self.assertIn("session_duration_policy_unreviewed", codes)
            self.assertIn("nutrition_target_policy_unreviewed", codes)
            self.assertEqual(len(data["energy"]), 7)
            self.assertEqual(len(data["macronutrients"]), 3)
            self.assertIn("known_days", data["weekly_energy"])
            self.assertGreater(data["weekly_energy"]["target_kcal"], 0)
            self.assertEqual(len(data["session_timing"]), 2)
            for timing in data["session_timing"]:
                self.assertEqual(timing["remaining_seconds"],
                                 timing["available_seconds"] - timing["known_seconds"])
            self.assertEqual(client.get("/api/weekly-plans/versions").json(), {"items": []})
            self.assertIn("No saved proposals yet", client.get("/weekly-plan").text)
