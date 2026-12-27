"""Check revision explanations and current readiness before approval."""

from backend.services.plan_content import PlanContentReview
from backend.services.plan_readiness import PlanReadinessReview
from backend.services.plan_snapshots import PlanContentSnapshot
from backend.services.plan_revision_reasons import RevisionExplanation, explain_plan_revision
from backend.services.plan_versions import (
    InvalidPlanApproval, PlanApprovalConflict, PlanApprovalDecision, PlanChangeProposal,
    PlanVersionReference, decide_plan_approval,
)


def decide_revision_approval(
    proposal: PlanChangeProposal, active: PlanVersionReference | None,
    approved_version: PlanVersionReference | None, current_review: PlanReadinessReview | None,
    previous: PlanContentReview | PlanContentSnapshot | None, proposed: PlanContentReview | None,
    explanation: RevisionExplanation | None, *, confirmed: bool,
) -> PlanApprovalDecision:
    """Decide a revision using server loaded content and a fresh readiness review."""
    if confirmed is not True:
        raise InvalidPlanApproval("Explicit confirmation is required.")
    if type(proposal) is not PlanChangeProposal or proposal.base_version_id is None:
        raise InvalidPlanApproval("Provide a revision proposal.")
    if proposal.status == "approved":
        # A retry returns the original version without creating another one.
        return decide_plan_approval(proposal, active, approved_version, "", confirmed=True)
    if type(current_review) is not PlanReadinessReview:
        raise InvalidPlanApproval("Provide a current readiness review.")
    decision = decide_plan_approval(proposal, active, approved_version, current_review.source_digest, confirmed=True)
    if (active is None or current_review.owner_id != proposal.owner_id
            or current_review.content_digest != proposal.plan_digest or not current_review.ready_for_proposal):
        raise PlanApprovalConflict("The revision is not ready for approval.")
    if (type(previous) not in (PlanContentReview, PlanContentSnapshot) or type(proposed) is not PlanContentReview
            or type(explanation) is not RevisionExplanation):
        raise InvalidPlanApproval("Provide the revision content and explanations.")
    expected = explain_plan_revision(active, proposal, previous, proposed, explanation.reasons)
    if explanation != expected:
        raise PlanApprovalConflict("The revision explanations changed. Create a new proposal.")
    return decision
