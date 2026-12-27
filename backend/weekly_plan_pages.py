"""Private weekly plan history and review pages."""

from uuid import UUID

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool

from backend.catalogs import load_exercises, load_foods
from backend.config import DatabaseConfigurationError
from backend.guards import optional_account
from backend.routes import templates
from backend.weekly_plans import (
    list_weekly_plan_proposals, list_weekly_plan_versions,
    read_weekly_plan_proposal, read_weekly_plan_version,
)

router = APIRouter()
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def page(request, name, context, status=200):
    return templates.TemplateResponse(request=request, name=name, context=context, status_code=status,
                                      headers={"Cache-Control": "no-store"})


async def identity_or_redirect(request):
    identity = await optional_account(request)
    return identity if identity is not None else RedirectResponse("/login", status_code=303)


@router.get("/weekly-plan", response_class=HTMLResponse)
async def weekly_plan_home(request: Request):
    try:
        identity = await identity_or_redirect(request)
        if isinstance(identity, RedirectResponse):
            return identity
        versions = await run_in_threadpool(list_weekly_plan_versions, identity.user_id)
        proposals = await run_in_threadpool(list_weekly_plan_proposals, identity.user_id)
    except (DatabaseConfigurationError, SQLAlchemyError):
        return page(request, "weekly-plan.html", {"unavailable": True}, 503)
    return page(request, "weekly-plan.html", {"versions": versions, "proposals": proposals})


@router.get("/weekly-plan/draft", response_class=HTMLResponse)
async def weekly_plan_draft_page(request: Request):
    try:
        identity = await identity_or_redirect(request)
        if isinstance(identity, RedirectResponse):
            return identity
        exercises, foods = await run_in_threadpool(lambda: (load_exercises(), load_foods()))
    except (DatabaseConfigurationError, SQLAlchemyError, ValueError):
        return page(request, "weekly-plan-draft.html", {"unavailable": True}, 503)
    return page(request, "weekly-plan-draft.html",
                {"weekdays": WEEKDAYS, "exercises": exercises, "foods": foods})


@router.get("/weekly-plan/versions/{version_id}", response_class=HTMLResponse)
async def weekly_plan_version_page(request: Request, version_id: UUID):
    try:
        identity = await identity_or_redirect(request)
        if isinstance(identity, RedirectResponse):
            return identity
        result = await run_in_threadpool(read_weekly_plan_version, identity.user_id, version_id)
    except (DatabaseConfigurationError, SQLAlchemyError, ValueError):
        return page(request, "weekly-plan-detail.html", {"unavailable": True}, 503)
    if result is None:
        return page(request, "weekly-plan-detail.html", {}, 404)
    reference, snapshot = result
    return page(request, "weekly-plan-detail.html",
                {"version": reference, "snapshot": snapshot, "weekdays": WEEKDAYS})


@router.get("/weekly-plan/proposals/{proposal_id}", response_class=HTMLResponse)
async def weekly_plan_proposal_page(request: Request, proposal_id: UUID):
    try:
        identity = await identity_or_redirect(request)
        if isinstance(identity, RedirectResponse):
            return identity
        result = await run_in_threadpool(read_weekly_plan_proposal, identity.user_id, proposal_id)
    except (DatabaseConfigurationError, SQLAlchemyError, ValueError):
        return page(request, "weekly-plan-detail.html", {"unavailable": True}, 503)
    if result is None:
        return page(request, "weekly-plan-detail.html", {}, 404)
    reference, snapshot, reasons = result
    return page(request, "weekly-plan-detail.html",
                {"proposal": reference, "snapshot": snapshot, "reasons": reasons, "weekdays": WEEKDAYS})
