"""Guarded API for the owner's prior band-assisted pull-up experience report."""

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from backend.assisted_pullup_capabilities import (
    read_assisted_pullup_capability,
    save_assisted_pullup_capability,
)
from backend.guards import AuthenticatedAccount, require_same_origin
from backend.profiles import read_profile
from backend.request_validation import read_json
from backend.schemas import AssistedPullupCapabilityInput, AssistedPullupCapabilityResponse
from backend.services.assisted_pullup_capability import validate_assisted_pullup_capability


router = APIRouter(prefix="/api/assisted-pullup-capability")
MAX_ASSISTED_PULLUP_CAPABILITY_BYTES = 2048


@router.get("", response_model=AssistedPullupCapabilityResponse)
async def get_assisted_pullup_capability(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    if await run_in_threadpool(read_profile, identity.user_id) is None:
        raise HTTPException(409, "Save your basic profile first.")
    details = await run_in_threadpool(read_assisted_pullup_capability, identity.user_id)
    if details is None:
        raise HTTPException(404, "Choose your prior-experience answer first.")
    return AssistedPullupCapabilityResponse(answer=details.answer)


@router.put("", response_model=AssistedPullupCapabilityResponse,
            dependencies=[Depends(require_same_origin)])
async def update_assisted_pullup_capability(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    values = await read_json(request, MAX_ASSISTED_PULLUP_CAPABILITY_BYTES)
    try:
        incoming = AssistedPullupCapabilityInput.model_validate(values)
    except ValidationError:
        raise HTTPException(422, "Choose one prior-experience answer.") from None
    details = validate_assisted_pullup_capability(incoming.answer)
    if await run_in_threadpool(read_profile, identity.user_id) is None:
        raise HTTPException(409, "Save your basic profile first.")
    saved = await run_in_threadpool(save_assisted_pullup_capability, identity.user_id, details)
    return AssistedPullupCapabilityResponse(answer=saved.answer)
