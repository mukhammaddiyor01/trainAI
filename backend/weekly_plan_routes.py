"""Authenticated weekly plan proposals, approvals, and version reads."""

from collections import Counter
from dataclasses import asdict
import json
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from backend.guards import AuthenticatedAccount, require_same_origin
from backend.request_validation import read_json
from backend.schemas import CalorieApprovalInput
from backend.services.plan_versions import PlanApprovalConflict
from backend.weekly_plan_schemas import (
    ChangeReasonEntry, DayEntry, WeeklyPlanDayResponse, WeeklyProposalInput, WeeklyProposalResponse,
    WeeklyVersionListResponse, WeeklyVersionResponse, WeeklyDraftReviewInput, WeeklyDraftReviewResponse,
    DraftIssueCount, DraftEnergyDay, DraftSessionTiming, DraftWeeklyEnergy, DraftNutrientCoverage, DraftShoppingItem, DraftReasonKey, DraftChangeDetail,
)
from backend.weekly_plans import (
    WeeklyPlanNotFound, WeeklyPlanNotReady, approve_weekly_plan_proposal, create_weekly_plan_proposal,
    list_weekly_plan_versions, read_weekly_plan_proposal, read_weekly_plan_version, review_weekly_plan_draft,
)


def reject_query(request: Request):
    if request.query_params:
        raise HTTPException(422, "Query parameters are not supported.")


router = APIRouter(prefix="/api/weekly-plans", dependencies=[Depends(reject_query)])
MAX_DRAFT_BYTES = 65536


def proposal_response(proposal):
    return WeeklyProposalResponse(proposal_id=proposal.id, base_version_id=proposal.base_version_id,
                                  status=proposal.status)


def version_response(version):
    return WeeklyVersionResponse(version_id=version.id, proposal_id=version.proposal_id,
                                 version=version.number, status=version.status)


def day_response(snapshot, weekday, reasons=()):
    day = snapshot.days[weekday - 1]
    # Convert immutable tuples into the JSON arrays required by the strict schema.
    value = json.loads(json.dumps(asdict(day), allow_nan=False))
    entries = [ChangeReasonEntry(weekday=r.key.weekday, kind=r.key.kind, item_id=r.key.item_id,
                                 explanation=r.explanation) for r in reasons if r.key.weekday == weekday]
    return WeeklyPlanDayResponse(day=DayEntry.model_validate(value), reasons=entries)


def require_weekday(weekday: int):
    if not 1 <= weekday <= 7:
        raise HTTPException(422, "Choose a weekday from 1 to 7.")


@router.post("/draft-review", response_model=WeeklyDraftReviewResponse,
             dependencies=[Depends(require_same_origin)])
async def review_draft(request: Request, identity: AuthenticatedAccount):
    values = await read_json(request, MAX_DRAFT_BYTES)
    try:
        draft = WeeklyDraftReviewInput.model_validate(values)
    except ValidationError:
        raise HTTPException(422, "Check the weekly draft.") from None
    try:
        draft_review = await run_in_threadpool(review_weekly_plan_draft, identity.user_id,
                                         tuple(day.to_day() for day in draft.days))
    except WeeklyPlanNotReady:
        raise HTTPException(409, "Complete the saved plan inputs first.") from None
    except ValueError:
        raise HTTPException(422, "The draft could not be validated.") from None
    review = draft_review.readiness
    counts = Counter(issue.code for issue in review.issues)
    return WeeklyDraftReviewResponse(
        ready_for_proposal=review.ready_for_proposal,
        base_version_id=draft_review.base_version_id,
        required_reasons=[DraftReasonKey(**asdict(key)) for key in draft_review.required_reasons],
        change_details=[DraftChangeDetail(**asdict(detail)) for detail in draft_review.change_details[:50]],
        details_truncated=len(draft_review.change_details) > 50,
        issues=[DraftIssueCount(code=code, count=count) for code, count in sorted(counts.items())],
        energy=[DraftEnergyDay(**asdict(day)) for day in review.energy_differences],
        weekly_energy=DraftWeeklyEnergy(**asdict(review.weekly_energy)),
        macronutrients=[DraftNutrientCoverage(**asdict(item)) for item in review.macronutrients],
        shopping_items=[DraftShoppingItem(**asdict(item)) for item in review.shopping_items],
        session_timing=[DraftSessionTiming(
            weekday=timing.weekday, available_seconds=timing.available_seconds,
            known_seconds=timing.known_seconds, remaining_seconds=timing.seconds_after_known_work,
            has_untimed_repetitions=timing.has_untimed_repetitions, capacity_status=timing.capacity_status,
        ) for timing in review.session_timing],
    )


@router.post("/proposals", response_model=WeeklyProposalResponse, status_code=201,
             dependencies=[Depends(require_same_origin)])
async def create_proposal(request: Request, identity: AuthenticatedAccount):
    values = await read_json(request, MAX_DRAFT_BYTES)
    try:
        draft = WeeklyProposalInput.model_validate(values)
    except ValidationError:
        raise HTTPException(422, "Check the weekly draft and explanations.") from None
    try:
        proposal = await run_in_threadpool(create_weekly_plan_proposal, identity.user_id,
                                          tuple(day.to_day() for day in draft.days),
                                          tuple(reason.to_reason() for reason in draft.reasons),
                                          expected_base_version_id=(UUID(draft.expected_base_version_id)
                                                                    if draft.expected_base_version_id else None),
                                          check_base="expected_base_version_id" in draft.model_fields_set)
    except WeeklyPlanNotReady:
        raise HTTPException(409, "The plan inputs or catalog need review.") from None
    except PlanApprovalConflict:
        raise HTTPException(409, "The active plan changed. Create a new proposal.") from None
    except ValueError:
        raise HTTPException(422, "The draft or explanations could not be validated.") from None
    return proposal_response(proposal)


@router.get("/proposals/{proposal_id}", response_model=WeeklyProposalResponse)
async def get_proposal(proposal_id: UUID, identity: AuthenticatedAccount):
    result = await run_in_threadpool(read_weekly_plan_proposal, identity.user_id, proposal_id)
    if result is None:
        raise HTTPException(404, "Proposal not found.")
    return proposal_response(result[0])


@router.get("/proposals/{proposal_id}/days/{weekday}", response_model=WeeklyPlanDayResponse)
async def get_proposal_day(proposal_id: UUID, weekday: int, identity: AuthenticatedAccount):
    require_weekday(weekday)
    result = await run_in_threadpool(read_weekly_plan_proposal, identity.user_id, proposal_id)
    if result is None:
        raise HTTPException(404, "Proposal not found.")
    return day_response(result[1], weekday, result[2])


@router.post("/proposals/{proposal_id}/approve", response_model=WeeklyVersionResponse,
             dependencies=[Depends(require_same_origin)])
async def approve_proposal(proposal_id: UUID, request: Request, identity: AuthenticatedAccount):
    values = await read_json(request, 2048)
    try:
        CalorieApprovalInput.model_validate(values)
    except ValidationError:
        raise HTTPException(422, "Explicit confirmation is required.") from None
    try:
        version = await run_in_threadpool(approve_weekly_plan_proposal, identity.user_id, proposal_id, confirmed=True)
    except WeeklyPlanNotFound:
        raise HTTPException(404, "Proposal not found.") from None
    except (PlanApprovalConflict, ValueError):
        raise HTTPException(409, "The proposal needs review. Create a new proposal.") from None
    return version_response(version)


@router.get("/versions", response_model=WeeklyVersionListResponse)
async def list_versions(identity: AuthenticatedAccount):
    versions = await run_in_threadpool(list_weekly_plan_versions, identity.user_id)
    return WeeklyVersionListResponse(items=[version_response(version) for version in versions])


@router.get("/versions/active", response_model=WeeklyVersionResponse)
async def active_version(identity: AuthenticatedAccount):
    result = await run_in_threadpool(read_weekly_plan_version, identity.user_id)
    if result is None:
        raise HTTPException(404, "No active weekly plan.")
    return version_response(result[0])


@router.get("/versions/{version_id}", response_model=WeeklyVersionResponse)
async def get_version(version_id: UUID, identity: AuthenticatedAccount):
    result = await run_in_threadpool(read_weekly_plan_version, identity.user_id, version_id)
    if result is None:
        raise HTTPException(404, "Plan version not found.")
    return version_response(result[0])


@router.get("/versions/{version_id}/days/{weekday}", response_model=WeeklyPlanDayResponse)
async def get_version_day(version_id: UUID, weekday: int, identity: AuthenticatedAccount):
    require_weekday(weekday)
    result = await run_in_threadpool(read_weekly_plan_version, identity.user_id, version_id)
    if result is None:
        raise HTTPException(404, "Plan version not found.")
    return day_response(result[1], weekday)
