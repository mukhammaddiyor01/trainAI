"""Private weekly plan pages and explicit approval controls."""

import os
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import create_app
import test_weekly_plan_api as api_tests
import test_weekly_plan_storage as storage_tests


class WeeklyPlanPageGuardTests(unittest.TestCase):
    def test_anonymous_pages_redirect_to_login(self):
        with TestClient(create_app(), base_url="http://127.0.0.1") as client:
            for path in ("/weekly-plan", f"/weekly-plan/versions/{uuid4()}",
                         f"/weekly-plan/proposals/{uuid4()}"):
                response = client.get(path, follow_redirects=False)
                self.assertEqual(response.status_code, 303)
                self.assertEqual(response.headers["location"], "/login")


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class WeeklyPlanPageDatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        api_tests.WeeklyPlanApiTests.setUpClass()

    @patch("backend.weekly_plans.review_plan_readiness", side_effect=storage_tests.simulated_ready)
    def test_private_review_and_approved_history(self, _review):
        helpers = api_tests.WeeklyPlanApiTests()
        with TestClient(create_app(), base_url="http://127.0.0.1") as owner_client, TestClient(
                create_app(), base_url="http://127.0.0.1") as other:
            owner, headers = helpers.sign_in(owner_client)
            helpers.sign_in(other)
            self.assertIn("No approved versions yet", owner_client.get("/weekly-plan").text)
            helpers.seed(owner)
            created = owner_client.post("/api/weekly-plans/proposals", json=helpers.draft(), headers=headers)
            self.assertEqual(created.status_code, 201, created.text)
            proposal_id = created.json()["proposal_id"]
            path = f"/weekly-plan/proposals/{proposal_id}"
            self.assertEqual(other.get(path).status_code, 404)
            self.assertNotIn(proposal_id, other.get("/weekly-plan").text)
            review = owner_client.get(path)
            self.assertEqual(review.status_code, 200)
            self.assertEqual(review.headers["cache-control"], "no-store")
            for day in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"):
                self.assertIn(day, review.text)
            self.assertIn('id="confirm-plan"', review.text)
            self.assertIn('id="approve-plan"', review.text)
            self.assertIn(proposal_id, owner_client.get("/weekly-plan").text)
            approved = owner_client.post(f"/api/weekly-plans/proposals/{proposal_id}/approve",
                                         json={"confirm": True}, headers=headers)
            self.assertEqual(approved.status_code, 200, approved.text)
            version_id = approved.json()["version_id"]
            version_path = f"/weekly-plan/versions/{version_id}"
            self.assertEqual(other.get(version_path).status_code, 404)
            version = owner_client.get(version_path)
            self.assertEqual(version.status_code, 200)
            self.assertIn("Plan version 1", version.text)
            self.assertNotIn('id="approve-plan"', version.text)
            self.assertNotIn('id="approve-plan"', owner_client.get(path).text)
