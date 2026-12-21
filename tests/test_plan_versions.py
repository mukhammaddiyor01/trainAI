"""Exercise plan approval decisions independently of persistence."""

from dataclasses import replace
import unittest
from uuid import uuid4

from backend.services.plan_versions import (
    InvalidPlanApproval, PlanApprovalConflict, PlanChangeProposal, PlanVersionReference, decide_plan_approval,
)


class PlanApprovalTests(unittest.TestCase):
    def setUp(self):
        self.owner = uuid4()
        self.source = "a" * 64
        self.plan = "b" * 64
        self.proposal = PlanChangeProposal(uuid4(), self.owner, None, self.source, self.plan, "pending")
        self.active = PlanVersionReference(uuid4(), self.owner, uuid4(), 2, "c" * 64, "active")

    def decide(self, proposal=None, active=None, approved=None, source=None, confirmed=True):
        return decide_plan_approval(proposal or self.proposal, active, approved,
                                    self.source if source is None else source, confirmed=confirmed)

    def test_initial_and_replacement_versions(self):
        self.assertEqual(self.decide().new_version_number, 1)
        proposal = replace(self.proposal, base_version_id=self.active.id)
        result = self.decide(proposal, self.active)
        self.assertIsNone(result.existing_version_id)
        self.assertEqual(result.new_version_number, 3)

    def test_confirmation_and_snapshot_are_required(self):
        for confirmed in (False, 1, None):
            with self.assertRaises(InvalidPlanApproval):
                self.decide(confirmed=confirmed)
        with self.assertRaises(InvalidPlanApproval):
            self.decide(source="invalid")
        with self.assertRaises(PlanApprovalConflict):
            self.decide(source="d" * 64)
        with self.assertRaises(PlanApprovalConflict):
            self.decide(active=self.active)
        with self.assertRaises(PlanApprovalConflict):
            self.decide(replace(self.proposal, base_version_id=self.active.id))

    def test_retry_returns_original_even_after_supersession(self):
        proposal = replace(self.proposal, status="approved")
        original = PlanVersionReference(uuid4(), self.owner, proposal.id, 1, self.plan, "superseded")
        result = self.decide(proposal, self.active, original, source="changed")
        self.assertEqual(result.existing_version_id, original.id)
        self.assertIsNone(result.new_version_number)
        with self.assertRaises(PlanApprovalConflict):
            self.decide(proposal, self.active)
        with self.assertRaises(PlanApprovalConflict):
            self.decide(proposal, None, replace(original, status="active"))

    def test_foreign_or_inconsistent_versions_are_rejected(self):
        with self.assertRaises(PlanApprovalConflict):
            self.decide(active=replace(self.active, owner_id=uuid4()))
        approved = PlanVersionReference(uuid4(), self.owner, self.proposal.id, 1, self.plan, "active")
        with self.assertRaises(PlanApprovalConflict):
            self.decide(approved=approved)
        for bad in (replace(approved, owner_id=uuid4()), replace(approved, proposal_id=uuid4()),
                    replace(approved, plan_digest="d" * 64)):
            with self.assertRaises(PlanApprovalConflict):
                self.decide(replace(self.proposal, status="approved"), approved=bad)
        result = self.decide(replace(self.proposal, status="approved"), approved, approved)
        self.assertEqual(result.existing_version_id, approved.id)

    def test_invalid_version_and_proposal_fields(self):
        for proposal in (replace(self.proposal, source_digest="x"), replace(self.proposal, status="active"),
                         replace(self.proposal, owner_id="other")):
            with self.assertRaises(InvalidPlanApproval):
                self.decide(proposal)
        for active in (replace(self.active, number=True), replace(self.active, number=0),
                       replace(self.active, plan_digest="invalid")):
            with self.assertRaises(InvalidPlanApproval):
                self.decide(active=active)
