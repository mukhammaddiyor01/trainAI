"""Exercise weekly plan transactions with synthetic inputs in disposable PostgreSQL."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import os
import unittest
from unittest.mock import patch
from uuid import uuid4

from sqlalchemy import select

from backend.accounts import register_account
from backend.calorie_proposals import create_calorie_proposal
from backend.calorie_targets import approve_calorie_proposal
from backend.database import close_database, session_scope
from backend.energy_preferences import save_energy_preferences
from backend.food_preferences import save_food_preferences
from backend.goals import save_goal
from backend.models import WeeklyPlanProposal, WeeklyPlanVersion
from backend.movement_limitations import save_movement_limitations
from backend.profiles import save_profile
from backend.services.energy_preferences import validate_energy_preferences
from backend.services.food_preferences import validate_food_preferences
from backend.services.movement_limitations import validate_movement_limitations
from backend.services.plan_changes import compare_plan_content
from backend.services.plan_content import PlannedDay, PlannedExercise, PlannedMeal, PlannedPortion
from backend.services.plan_readiness import review_plan_readiness
from backend.services.plan_revision_reasons import PlanChangeReason, plan_change_keys
from backend.services.plan_snapshots import decode_plan_snapshot, encode_plan_content
from backend.services.plan_versions import PlanApprovalConflict
from backend.services.profiles import validate_profile
from backend.services.training_preferences import validate_training_preferences
from backend.training_preferences import save_training_preferences
from backend.weekly_plans import (
    WeeklyPlanNotFound, WeeklyPlanNotReady, approve_weekly_plan_proposal, create_weekly_plan_proposal,
)
import test_accounts_database as database_tests


def simulated_ready(**kwargs):
    # Exercise the transaction independently of the unresolved catalog policies.
    return replace(review_plan_readiness(**kwargs), issues=())


@unittest.skipUnless(os.environ.get("TRAINAI_TEST_DATABASE_URL"), "Disposable PostgreSQL not configured")
class WeeklyPlanStorageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database_tests.AccountDatabaseTests.setUpClass()

    @classmethod
    def tearDownClass(cls):
        close_database()

    def owner(self):
        owner = register_account("weekly_" + uuid4().hex[:12], "synthetic weekly password").user_id
        save_profile(owner, validate_profile(30, 175, 70, "UTC"))
        save_goal(owner, "maintain", None)
        save_energy_preferences(owner, validate_energy_preferences("male", "active", "general_adult"))
        save_training_preferences(owner, validate_training_preferences("beginner", "mostly_seated", (), (1, 3), 30))
        save_food_preferences(owner, validate_food_preferences("mixed", "none_reported", (), "standard", 20, ("08:00",)))
        save_movement_limitations(owner, validate_movement_limitations("none_reported"))
        approve_calorie_proposal(owner, create_calorie_proposal(owner, 0).id)
        return owner

    def days(self, grams=100):
        exercise = PlannedExercise("exercise-plank", 2, None, 15, 30, "non_consecutive_days")
        meal = PlannedMeal("08:00", (PlannedPortion("food-fdc-173944", grams),))
        return tuple(PlannedDay(day, (exercise,) if day in (1, 3) else (), (meal,)) for day in range(1, 8))

    def test_current_catalog_blocks_storage(self):
        owner = self.owner()
        with self.assertRaises(WeeklyPlanNotReady):
            create_weekly_plan_proposal(owner, self.days())
        with session_scope() as session:
            self.assertEqual(session.scalars(select(WeeklyPlanProposal).where(
                WeeklyPlanProposal.user_id == owner)).all(), [])

    @patch("backend.weekly_plans.review_plan_readiness", side_effect=simulated_ready)
    def test_approval_is_private_idempotent_and_preserves_revisions(self, _review):
        owner, other = self.owner(), self.owner()
        first = create_weekly_plan_proposal(owner, self.days())
        competing = create_weekly_plan_proposal(owner, self.days(120))
        with self.assertRaises(WeeklyPlanNotFound):
            approve_weekly_plan_proposal(other, first.id, confirmed=True)
        with self.assertRaises(ValueError):
            approve_weekly_plan_proposal(owner, first.id, confirmed=False)
        with ThreadPoolExecutor(max_workers=2) as pool:
            versions = list(pool.map(lambda _: approve_weekly_plan_proposal(owner, first.id, confirmed=True), range(2)))
        self.assertEqual(versions[0], versions[1])
        with self.assertRaises(PlanApprovalConflict):
            approve_weekly_plan_proposal(owner, competing.id, confirmed=True)
        with session_scope() as session:
            base = session.get(WeeklyPlanVersion, versions[0].id)
            previous = decode_plan_snapshot(base.content, base.plan_digest)
        from backend.weekly_plans import _content_review, _plan_inputs
        from backend.database import lock_profile
        with session_scope() as session:
            inputs = _plan_inputs(session, owner, lock_profile(session, owner))
            proposed = _content_review(self.days(150), inputs)
        reasons = tuple(PlanChangeReason(key, "Requested portion change.")
                        for key in plan_change_keys(compare_plan_content(previous, proposed)))
        second = create_weekly_plan_proposal(owner, self.days(150), reasons)
        version = approve_weekly_plan_proposal(owner, second.id, confirmed=True)
        self.assertEqual(version.number, 2)
        self.assertEqual(approve_weekly_plan_proposal(owner, first.id, confirmed=True).status, "superseded")
        with session_scope() as session:
            rows = session.scalars(select(WeeklyPlanVersion).where(WeeklyPlanVersion.user_id == owner)
                                   .order_by(WeeklyPlanVersion.version)).all()
            self.assertEqual([(r.version, r.status) for r in rows], [(1, "superseded"), (2, "active")])

    @patch("backend.weekly_plans.review_plan_readiness", side_effect=simulated_ready)
    def test_changed_inputs_and_corrupt_content_reject_without_activation(self, _review):
        owner = self.owner()
        first = create_weekly_plan_proposal(owner, self.days())
        save_training_preferences(owner, validate_training_preferences("beginner", "mostly_seated", (), (1, 3), 40))
        with self.assertRaises(PlanApprovalConflict):
            approve_weekly_plan_proposal(owner, first.id, confirmed=True)
        second = create_weekly_plan_proposal(owner, self.days())
        with session_scope() as session:
            row = session.get(WeeklyPlanProposal, second.id)
            altered = encode_plan_content(_content_for_test(owner, self.days(200)))
            row.content = altered
        with self.assertRaises(ValueError):
            approve_weekly_plan_proposal(owner, second.id, confirmed=True)
        with session_scope() as session:
            self.assertEqual(session.scalars(select(WeeklyPlanVersion).where(
                WeeklyPlanVersion.user_id == owner)).all(), [])
            self.assertEqual(session.get(WeeklyPlanProposal, second.id).status, "pending")


def _content_for_test(owner, days):
    from backend.database import lock_profile
    from backend.weekly_plans import _content_review, _plan_inputs
    with session_scope() as session:
        return _content_review(days, _plan_inputs(session, owner, lock_profile(session, owner)))
