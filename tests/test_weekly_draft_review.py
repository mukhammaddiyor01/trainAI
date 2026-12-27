"""Read-only weekly draft review with real readiness rules."""

import os
import unittest

from fastapi.testclient import TestClient

from backend.main import create_app
import test_weekly_plan_api as api_tests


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
