"""Guarded API for the owner's explicit front-plank capability self-report."""

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from backend.guards import AuthenticatedAccount, require_same_origin
from backend.plank_capabilities import read_plank_capability, save_plank_capability
from backend.profiles import read_profile
from backend.request_validation import read_json
from backend.schemas import PlankCapabilityInput, PlankCapabilityResponse
from backend.services.plank_capability import validate_plank_capability


router = APIRouter(prefix="/api/plank-capability")
MAX_PLANK_CAPABILITY_BYTES = 2048


@router.get("", response_model=PlankCapabilityResponse)
async def get_plank_capability(identity: AuthenticatedAccount):
    details = await run_in_threadpool(read_plank_capability, identity.user_id)
    if details is None:
        raise HTTPException(404, "Choose your front-plank capability answer first.")
    return PlankCapabilityResponse(answer=details.answer)


@router.put("", response_model=PlankCapabilityResponse,
            dependencies=[Depends(require_same_origin)])
async def update_plank_capability(request: Request, identity: AuthenticatedAccount):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")
    values = await read_json(request, MAX_PLANK_CAPABILITY_BYTES)
    try:
        incoming = PlankCapabilityInput.model_validate(values)
    except ValidationError:
        raise HTTPException(422, "Choose one front-plank capability answer.") from None
    details = validate_plank_capability(incoming.answer)
    if await run_in_threadpool(read_profile, identity.user_id) is None:
        raise HTTPException(409, "Save your basic profile first.")
    saved = await run_in_threadpool(save_plank_capability, identity.user_id, details)
    return PlankCapabilityResponse(answer=saved.answer)
