"""Decide whether a weekly plan proposal can become a version."""

from dataclasses import dataclass
import re
from uuid import UUID


class InvalidPlanApproval(ValueError):
    """The supplied approval data violates the version contract."""


class PlanApprovalConflict(ValueError):
    """The proposal is stale or its approval record is inconsistent."""


@dataclass(frozen=True)
class PlanChangeProposal:
    id: UUID
    owner_id: UUID
    base_version_id: UUID | None
    source_digest: str
    plan_digest: str
    status: str


@dataclass(frozen=True)
class PlanVersionReference:
    id: UUID
    owner_id: UUID
    proposal_id: UUID
    number: int
    plan_digest: str
    status: str


@dataclass(frozen=True)
class PlanApprovalDecision:
    existing_version_id: UUID | None
    new_version_number: int | None


def _valid_digest(value: str) -> bool:
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _validate_version(version: PlanVersionReference) -> None:
    if (type(version) is not PlanVersionReference or type(version.id) is not UUID
            or type(version.owner_id) is not UUID or type(version.proposal_id) is not UUID
            or type(version.number) is not int or version.number < 1
            or not _valid_digest(version.plan_digest) or version.status not in ("active", "superseded")):
        raise InvalidPlanApproval("Provide a valid plan version reference.")


def decide_plan_approval(
    proposal: PlanChangeProposal, active: PlanVersionReference | None,
    approved_version: PlanVersionReference | None, current_source_digest: str, *, confirmed: bool,
) -> PlanApprovalDecision:
    """Resolve an explicit approval or retry before the storage transaction writes."""
    if confirmed is not True:
        raise InvalidPlanApproval("Explicit confirmation is required.")
    if (type(proposal) is not PlanChangeProposal or type(proposal.id) is not UUID
            or type(proposal.owner_id) is not UUID
            or (proposal.base_version_id is not None and type(proposal.base_version_id) is not UUID)
            or not _valid_digest(proposal.source_digest) or not _valid_digest(proposal.plan_digest)
            or proposal.status not in ("pending", "approved")):
        raise InvalidPlanApproval("Provide a valid plan proposal.")
    if active is not None:
        _validate_version(active)
        if active.owner_id != proposal.owner_id or active.status != "active":
            raise PlanApprovalConflict("The active version does not match this proposal.")
    if approved_version is not None:
        _validate_version(approved_version)
        if (approved_version.owner_id != proposal.owner_id or approved_version.proposal_id != proposal.id
                or approved_version.plan_digest != proposal.plan_digest):
            raise PlanApprovalConflict("The approved version does not match this proposal.")

    if proposal.status == "approved":
        if approved_version is None:
            raise PlanApprovalConflict("The approved version is unavailable.")
        if ((approved_version.status == "active" and active != approved_version)
                or (approved_version.status == "superseded" and (active is None
                    or active.id == approved_version.id or active.number <= approved_version.number))):
            raise PlanApprovalConflict("The approved version state is inconsistent.")
        return PlanApprovalDecision(approved_version.id, None)
    if approved_version is not None:
        raise PlanApprovalConflict("A pending proposal already has a version.")
    if not _valid_digest(current_source_digest):
        raise InvalidPlanApproval("Provide a valid current source digest.")
    if (proposal.base_version_id != (None if active is None else active.id)
            or proposal.source_digest != current_source_digest):
        raise PlanApprovalConflict("The plan or its inputs changed. Create a new proposal.")
    return PlanApprovalDecision(None, 1 if active is None else active.number + 1)
