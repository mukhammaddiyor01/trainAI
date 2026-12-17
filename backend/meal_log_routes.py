"""Guarded manual meal creation, correction, and recent history."""
from datetime import date, time
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from backend.guards import AuthenticatedAccount, require_same_origin
from backend.meal_logs import SavedMeal, list_recent_meal_logs, save_meal_log
from backend.request_validation import read_json
from backend.schemas import MealLogInput, MealLogListResponse, MealLogResponse, MealPortionResponse

router = APIRouter(prefix="/api/meal-logs")
MAX_MEAL_BODY_BYTES = 8192


def meal_response(meal: SavedMeal) -> MealLogResponse:
    nutrition = meal.details.nutrition
    return MealLogResponse(
        id=meal.id, local_date=meal.details.local_date, local_time=meal.details.local_time.strftime("%H:%M"),
        portions=[MealPortionResponse(**vars(portion)) for portion in nutrition.portions],
        energy_kcal=nutrition.energy_kcal, protein_g=nutrition.protein_g,
        fat_g=nutrition.fat_g, carbohydrate_g=nutrition.carbohydrate_g,
    )


def require_no_query(request: Request):
    if request.query_params:
        raise HTTPException(422, "Unexpected query fields.")


async def save_report(request: Request, identity, meal_id=None):
    require_no_query(request)
    values = await read_json(request, MAX_MEAL_BODY_BYTES)
    try:
        incoming = MealLogInput.model_validate(values)
    except ValidationError:
        raise HTTPException(422, "Enter a valid date, time and food portions.") from None
    saved = await run_in_threadpool(save_meal_log, identity.user_id, date.fromisoformat(incoming.local_date),
                                   time.fromisoformat(incoming.local_time),
                                   [(p.food_id, p.grams) for p in incoming.portions], meal_id)
    return meal_response(saved)


@router.get("", response_model=MealLogListResponse)
async def list_meals(request: Request, identity: AuthenticatedAccount):
    require_no_query(request)
    meals = await run_in_threadpool(list_recent_meal_logs, identity.user_id)
    # Full portions can be large; keep the response within the shared JSON budget.
    return MealLogListResponse(items=[meal_response(meal) for meal in meals[:4]])


@router.post("", response_model=MealLogResponse, status_code=201, dependencies=[Depends(require_same_origin)])
async def create_meal(request: Request, identity: AuthenticatedAccount):
    return await save_report(request, identity)


@router.put("/{meal_id}", response_model=MealLogResponse, dependencies=[Depends(require_same_origin)])
async def correct_meal(meal_id: UUID, request: Request, identity: AuthenticatedAccount):
    return await save_report(request, identity, meal_id)
