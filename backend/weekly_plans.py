"""Store and approve weekly plans in transactions scoped to the profile owner."""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import select

from backend.catalogs import load_exercises, load_foods
from backend.database import lock_profile, session_scope
from backend.models import (
    AssistedPullupCapability, CalorieProposal, CalorieTargetVersion, EnergyPreferences, FoodPreferences,
    Goal, MovementLimitations, PlankCapability, TrainingPreferences, WeeklyPlanProposal, WeeklyPlanVersion,
)
from backend.services.assisted_pullup_capability import validate_assisted_pullup_capability
from backend.services.energy_preferences import validate_energy_preferences
from backend.services.food_preferences import validate_food_preferences
from backend.services.goals import validate_goal
from backend.services.movement_limitations import validate_movement_limitations
from backend.services.plan_changes import PlanChangeDetail, compare_plan_content, describe_plan_changes
from backend.services.plan_content import PlannedDay, review_weekly_plan_content
from backend.services.plan_readiness import PlanReadinessReview, review_plan_readiness
from backend.services.plan_revision_approval import decide_revision_approval
from backend.services.plan_revision_reasons import (
    PlanChangeKey, PlanChangeReason, explain_plan_revision, plan_change_keys,
)
from backend.services.plan_snapshots import decode_plan_snapshot, encode_plan_content
from backend.services.plan_sources import PlanTargetReference, TargetCalculationInputs
from backend.services.plan_versions import (
    InvalidPlanApproval, PlanApprovalConflict, PlanChangeProposal, PlanVersionReference, decide_plan_approval,
)
from backend.services.plank_capability import validate_plank_capability
from backend.services.profiles import validate_profile
from backend.services.training_preferences import validate_training_preferences
from backend.training_preferences import EQUIPMENT_BITS


class WeeklyPlanNotFound(ValueError):
    """The requested plan record is unavailable to this owner."""


class WeeklyPlanNotReady(ValueError):
    """The current inputs or catalog cannot support a proposal."""


def _proposal_reference(row):
    return PlanChangeProposal(row.id, row.user_id, row.base_version_id, row.source_digest, row.plan_digest, row.status)


def _version_reference(row):
    return None if row is None else PlanVersionReference(
        row.id, row.user_id, row.proposal_id, row.version, row.plan_digest, row.status,
    )


def _active_version(session, user_id):
    return session.scalar(select(WeeklyPlanVersion).where(
        WeeklyPlanVersion.user_id == user_id, WeeklyPlanVersion.status == "active",
    ))


def _plan_inputs(session, user_id, profile_row):
    """Load inputs while holding the profile lock shared by all input writers."""
    training = session.get(TrainingPreferences, user_id)
    food = session.get(FoodPreferences, user_id)
    energy = session.get(EnergyPreferences, user_id)
    goal = session.get(Goal, user_id)
    movement = session.get(MovementLimitations, user_id)
    target = session.scalar(select(CalorieTargetVersion).where(
        CalorieTargetVersion.user_id == user_id, CalorieTargetVersion.status == "active",
    ))
    if any(row is None for row in (profile_row, training, food, energy, goal, movement, target)):
        raise WeeklyPlanNotReady("Complete the saved plan inputs first.")
    target_proposal = session.scalar(select(CalorieProposal).where(
        CalorieProposal.user_id == user_id, CalorieProposal.id == target.proposal_id,
    ))
    if target_proposal is None or target_proposal.status != "approved":
        raise WeeklyPlanNotReady("The active target needs review.")
    saved_goal = validate_goal(target_proposal.goal_direction, target_proposal.goal_starting_weight_kg,
                               target_proposal.goal_target_weight_kg)
    saved_energy = validate_energy_preferences(target_proposal.equation_sex, target_proposal.activity_category,
                                               target_proposal.context)
    reference = PlanTargetReference(
        target.id, user_id, target.version, target.status, target_proposal.adjustment_kcal,
        target.target_kcal_per_day, target_proposal.energy_method_version, target_proposal.policy_version,
        TargetCalculationInputs(target_proposal.profile_age, target_proposal.profile_height_cm,
                               target_proposal.profile_weight_kg, saved_goal, saved_energy),
    )
    plank = session.get(PlankCapability, user_id)
    assisted = session.get(AssistedPullupCapability, user_id)
    return dict(
        owner_id=user_id,
        profile=validate_profile(profile_row.age, profile_row.height_cm, profile_row.weight_kg, profile_row.timezone),
        goal=validate_goal(goal.direction, goal.starting_weight_kg, goal.target_weight_kg),
        training=validate_training_preferences(
            training.experience, training.activity,
            [name for bit, name in enumerate(EQUIPMENT_BITS) if training.equipment_mask & (1 << bit)],
            [day for day in range(1, 8) if training.weekday_mask & (1 << (day - 1))], training.session_minutes,
        ),
        food=validate_food_preferences(
            food.diet, food.allergy_status, food.allergies, food.budget_level, food.prep_minutes,
            [f"{minute // 60:02d}:{minute % 60:02d}" for minute in food.meal_minutes],
        ),
        energy=validate_energy_preferences(energy.equation_sex, energy.activity_category, energy.context),
        movement=validate_movement_limitations(movement.status), target=reference,
        exercises=load_exercises(), foods=load_foods(),
        plank=None if plank is None else validate_plank_capability(plank.answer),
        assisted_pullup=None if assisted is None else validate_assisted_pullup_capability(assisted.answer),
    )


def _content_review(days, inputs):
    return review_weekly_plan_content(days, inputs["training"], inputs["food"], inputs["movement"],
                                      inputs["exercises"], inputs["foods"], inputs["plank"])


def _stored_reasons(value):
    if type(value) is not list or not 1 <= len(value) <= 7 * (1000 + 8 + 1):
        raise PlanApprovalConflict("Stored revision explanations are invalid.")
    reasons = []
    for item in value:
        if (type(item) is not dict or set(item) != {"key", "explanation"}
                or type(item["key"]) is not dict or set(item["key"]) != {"weekday", "kind", "item_id"}):
            raise PlanApprovalConflict("Stored revision explanations are invalid.")
        reasons.append(PlanChangeReason(PlanChangeKey(**item["key"]), item["explanation"]))
    return tuple(reasons)


def create_weekly_plan_proposal(
    user_id: UUID, days: tuple[PlannedDay, ...], reasons: tuple[PlanChangeReason, ...] = (),
    *, expected_base_version_id: UUID | None = None, check_base: bool = False,
) -> PlanChangeProposal:
    with session_scope() as session:
        profile = lock_profile(session, user_id)
        inputs = _plan_inputs(session, user_id, profile)
        readiness = review_plan_readiness(days=days, **inputs)
        if not readiness.ready_for_proposal:
            raise WeeklyPlanNotReady("The plan has unresolved review issues.")
        content = _content_review(days, inputs)
        active = _active_version(session, user_id)
        if check_base and expected_base_version_id != (None if active is None else active.id):
            raise PlanApprovalConflict("The active plan changed. Review the draft again.")
        row = WeeklyPlanProposal(
            id=uuid4(), user_id=user_id, base_version_id=None if active is None else active.id,
            status="pending", source_digest=readiness.source_digest, plan_digest=content.digest,
            content=encode_plan_content(content), reasons=None, explanation_digest=None,
        )
        if active is None:
            if reasons != ():
                raise ValueError("An initial plan has no revision explanations.")
        else:
            previous = decode_plan_snapshot(active.content, active.plan_digest)
            explanation = explain_plan_revision(_version_reference(active), _proposal_reference(row), previous, content, reasons)
            row.reasons = [asdict(reason) for reason in explanation.reasons]
            row.explanation_digest = explanation.digest
        session.add(row)
        session.flush()
        return _proposal_reference(row)


def approve_weekly_plan_proposal(user_id: UUID, proposal_id: UUID, *, confirmed: bool) -> PlanVersionReference:
    if confirmed is not True:
        raise InvalidPlanApproval("Explicit confirmation is required.")
    with session_scope() as session:
        profile = lock_profile(session, user_id)
        if profile is None:
            raise WeeklyPlanNotFound("Proposal not found.")
        row = session.scalar(select(WeeklyPlanProposal).where(
            WeeklyPlanProposal.user_id == user_id, WeeklyPlanProposal.id == proposal_id,
        ).with_for_update())
        if row is None:
            raise WeeklyPlanNotFound("Proposal not found.")
        proposal = _proposal_reference(row)
        active_row = _active_version(session, user_id)
        active = _version_reference(active_row)
        if row.status == "approved":
            existing = session.scalar(select(WeeklyPlanVersion).where(
                WeeklyPlanVersion.user_id == user_id, WeeklyPlanVersion.proposal_id == proposal_id,
            ))
            decision = decide_plan_approval(proposal, active, _version_reference(existing), "", confirmed=True)
            return _version_reference(existing)

        saved = decode_plan_snapshot(row.content, row.plan_digest)
        try:
            inputs = _plan_inputs(session, user_id, profile)
            readiness = review_plan_readiness(days=saved.days, **inputs)
            content = _content_review(saved.days, inputs)
        except ValueError:
            raise PlanApprovalConflict("The saved inputs or plan need review.") from None
        if readiness.content_digest != saved.digest or content.digest != saved.digest:
            raise PlanApprovalConflict("The saved plan changed.")
        if proposal.base_version_id is None:
            decision = decide_plan_approval(proposal, active, None, readiness.source_digest, confirmed=True)
            if not readiness.ready_for_proposal or readiness.owner_id != user_id:
                raise PlanApprovalConflict("The plan is not ready for approval.")
            if row.reasons is not None or row.explanation_digest is not None:
                raise PlanApprovalConflict("The initial proposal has invalid explanations.")
        else:
            if active_row is None or active_row.id != proposal.base_version_id:
                raise PlanApprovalConflict("A newer plan is active.")
            previous = decode_plan_snapshot(active_row.content, active_row.plan_digest)
            explanation = explain_plan_revision(active, proposal, previous, content, _stored_reasons(row.reasons))
            if explanation.digest != row.explanation_digest:
                raise PlanApprovalConflict("The revision explanations changed.")
            decision = decide_revision_approval(proposal, active, None, readiness, previous, content,
                                                explanation, confirmed=True)
        now = datetime.now(timezone.utc)
        if active_row is not None:
            active_row.status = "superseded"
            active_row.superseded_at = now
            session.flush()
        version = WeeklyPlanVersion(id=uuid4(), user_id=user_id, proposal_id=proposal_id,
                                    version=decision.new_version_number, status="active",
                                    plan_digest=saved.digest, content=row.content, approved_at=now)
        session.add(version)
        row.status = "approved"
        row.approved_at = now
        session.flush()
        return _version_reference(version)


def read_weekly_plan_proposal(user_id: UUID, proposal_id: UUID):
    """Read a verified proposal snapshot for its owner."""
    with session_scope() as session:
        row = session.scalar(select(WeeklyPlanProposal).where(
            WeeklyPlanProposal.user_id == user_id, WeeklyPlanProposal.id == proposal_id,
        ))
        if row is None:
            return None
        snapshot = decode_plan_snapshot(row.content, row.plan_digest)
        reasons = () if row.reasons is None else _stored_reasons(row.reasons)
        return _proposal_reference(row), snapshot, reasons


def read_weekly_plan_version(user_id: UUID, version_id: UUID | None = None):
    """Read an owner version or the active version."""
    with session_scope() as session:
        statement = select(WeeklyPlanVersion).where(WeeklyPlanVersion.user_id == user_id)
        if version_id is None:
            statement = statement.where(WeeklyPlanVersion.status == "active")
        else:
            statement = statement.where(WeeklyPlanVersion.id == version_id)
        row = session.scalar(statement)
        if row is None:
            return None
        return _version_reference(row), decode_plan_snapshot(row.content, row.plan_digest)


def list_weekly_plan_versions(user_id: UUID) -> tuple[PlanVersionReference, ...]:
    with session_scope() as session:
        rows = session.scalars(select(WeeklyPlanVersion).where(WeeklyPlanVersion.user_id == user_id)
                               .order_by(WeeklyPlanVersion.version.desc()).limit(20)).all()
        return tuple(_version_reference(row) for row in rows)


def list_weekly_plan_proposals(user_id: UUID) -> tuple[PlanChangeProposal, ...]:
    """List the latest private proposals without decoding their content."""
    with session_scope() as session:
        rows = session.scalars(select(WeeklyPlanProposal).where(WeeklyPlanProposal.user_id == user_id)
                               .order_by(WeeklyPlanProposal.created_at.desc(), WeeklyPlanProposal.id.desc())
                               .limit(20)).all()
        return tuple(_proposal_reference(row) for row in rows)


@dataclass(frozen=True)
class WeeklyDraftReview:
    readiness: PlanReadinessReview
    base_version_id: UUID | None
    required_reasons: tuple[PlanChangeKey, ...]
    change_details: tuple[PlanChangeDetail, ...]


def review_weekly_plan_draft(user_id: UUID, days: tuple[PlannedDay, ...]) -> WeeklyDraftReview:
    """Review a draft and identify changes to the owner's current active version."""
    with session_scope() as session:
        profile = lock_profile(session, user_id)
        inputs = _plan_inputs(session, user_id, profile)
        readiness = review_plan_readiness(days=days, **inputs)
        active = _active_version(session, user_id)
        if active is None:
            return WeeklyDraftReview(readiness, None, (), ())
        previous = decode_plan_snapshot(active.content, active.plan_digest)
        proposed = _content_review(days, inputs)
        changes = compare_plan_content(previous, proposed)
        keys = plan_change_keys(changes)
        details = describe_plan_changes(previous, proposed, changes)
        return WeeklyDraftReview(readiness, active.id, keys, details)
