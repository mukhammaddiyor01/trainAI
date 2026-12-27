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
            self.assertEqual(client.post(path, json={}).status_code, 403)
            self.assertEqual(client.post(path, json={}, headers=origin).status_code, 401)


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class DraftReviewDatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        api_tests.WeeklyPlanApiTests.setUpClass()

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
            self.assertEqual(client.get("/api/weekly-plans/versions").json(), {"items": []})
            self.assertIn("No saved proposals yet", client.get("/weekly-plan").text)
