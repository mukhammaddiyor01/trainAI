"""Bind explicit reasons to changes in a pending plan revision."""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import re
from uuid import UUID

from backend.services.plan_changes import DayPlanChange, compare_plan_content
from backend.services.plan_content import PlanContentReview
from backend.services.plan_snapshots import PlanContentSnapshot
from backend.services.plan_versions import PlanChangeProposal, PlanVersionReference


@dataclass(frozen=True, order=True)
class PlanChangeKey:
    weekday: int
    kind: str
    item_id: str


@dataclass(frozen=True)
class PlanChangeReason:
    key: PlanChangeKey
    explanation: str


@dataclass(frozen=True)
class RevisionExplanation:
    proposal_id: UUID
    base_version_id: UUID
    previous_digest: str
    proposed_digest: str
    reasons: tuple[PlanChangeReason, ...]
    digest: str


def plan_change_keys(changes: tuple[DayPlanChange, ...]) -> tuple[PlanChangeKey, ...]:
    """Identify each change that needs an explanation."""
    keys = []
    for day in changes:
        keys.extend(PlanChangeKey(day.weekday, "exercise", entry.exercise_id) for entry in day.exercises)
        if day.exercise_order_changed:
            keys.append(PlanChangeKey(day.weekday, "exercise_order", ""))
        keys.extend(PlanChangeKey(day.weekday, "meal", meal.local_time) for meal in day.meals)
    return tuple(sorted(keys))


def explain_plan_revision(
    base: PlanVersionReference, proposal: PlanChangeProposal,
    previous: PlanContentReview | PlanContentSnapshot, proposed: PlanContentReview, reasons: tuple[PlanChangeReason, ...],
) -> RevisionExplanation:
    """Bind explicit explanations to the exact base and proposed content."""
    if (type(base) is not PlanVersionReference or type(proposal) is not PlanChangeProposal
            or type(base.id) is not UUID or type(base.owner_id) is not UUID
            or type(proposal.id) is not UUID or type(proposal.owner_id) is not UUID
            or type(base.number) is not int or base.number < 1
            or base.status != "active" or proposal.status != "pending"
            or base.owner_id != proposal.owner_id or base.id != proposal.base_version_id
            or type(proposal.source_digest) is not str
            or re.fullmatch(r"[0-9a-f]{64}", proposal.source_digest) is None):
        raise ValueError("Provide a pending proposal and its active base version.")
    changes = compare_plan_content(previous, proposed)
    if base.plan_digest != previous.digest or proposal.plan_digest != proposed.digest:
        raise ValueError("The content does not match the version and proposal.")
    required = plan_change_keys(changes)
    if not required:
        raise ValueError("A revision must contain at least one content change.")
    if type(reasons) is not tuple or len(reasons) != len(required):
        raise ValueError("Explain every change exactly once.")
    for reason in reasons:
        if (type(reason) is not PlanChangeReason or type(reason.key) is not PlanChangeKey
                or type(reason.key.weekday) is not int or type(reason.key.kind) is not str
                or type(reason.key.item_id) is not str or type(reason.explanation) is not str
                or not 1 <= len(reason.explanation.strip()) <= 240 or len(reason.explanation) > 240
                or not reason.explanation.isprintable()):
            raise ValueError("Provide bounded printable explanations.")
    if tuple(sorted(reason.key for reason in reasons)) != required:
        raise ValueError("Explain every change exactly once.")
    normalized = tuple(PlanChangeReason(reason.key, reason.explanation.strip())
                       for reason in sorted(reasons, key=lambda reason: reason.key))
    payload = {"format": "plan-revision-reasons-v1", "owner": str(base.owner_id),
               "proposal": str(proposal.id), "base": str(base.id), "source": proposal.source_digest,
               "previous": previous.digest, "proposed": proposed.digest,
               "reasons": [asdict(reason) for reason in normalized]}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return RevisionExplanation(proposal.id, base.id, previous.digest, proposed.digest,
                               normalized, sha256(encoded).hexdigest())
