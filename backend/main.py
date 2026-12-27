"""Compose the web shell without starting database or model operations."""

from contextlib import asynccontextmanager
from pathlib import Path
from threading import BoundedSemaphore

from fastapi import FastAPI
from fastapi.exceptions import ResponseValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from sqlalchemy.exc import SQLAlchemyError

from backend.account_pages import router as account_pages_router
from backend.accounts import InvalidCredentials, UsernameUnavailable
from backend.auth_routes import router as auth_router
from backend.config import DatabaseConfigurationError
from backend.database import close_database
from backend.services.accounts import InvalidAccountInput
from backend.routes import router
from backend.profile_routes import router as profile_router
from backend.services.profiles import InvalidProfile
from backend.services.goals import InvalidGoal
from backend.services.training_preferences import InvalidTrainingPreferences
from backend.services.movement_limitations import InvalidMovementLimitations
from backend.services.weight_entries import InvalidWeightEntry
from backend.services.sleep_entries import InvalidSleepEntry
from backend.services.workout_logs import InvalidWorkoutLog
from backend.services.workout_experiences import InvalidWorkoutExperience
from backend.services.meal_logs import InvalidMealLog
from backend.meal_logs import MealProfileRequired, MealNotFound
from backend.meal_log_routes import router as meal_log_router
from backend.meal_review_routes import router as meal_review_router
from backend.workout_review_routes import router as workout_review_router
from backend.services.food_preferences import InvalidFoodPreferences
from backend.services.energy_preferences import InvalidEnergyPreferences
from backend.services.plank_capability import InvalidPlankCapability
from backend.services.assisted_pullup_capability import InvalidAssistedPullupCapability
from backend.energy_preference_routes import router as energy_preference_router
from backend.energy_estimate_routes import router as energy_estimate_router
from backend.calorie_preview_routes import router as calorie_preview_router
from backend.calorie_proposal_routes import router as calorie_proposal_router
from backend.calorie_target_routes import router as calorie_target_router
from backend.weekly_plan_routes import router as weekly_plan_router
from backend.weekly_plan_pages import router as weekly_plan_pages_router
from backend.food_preference_routes import router as food_preference_router
from backend.training_preference_routes import router as training_preference_router
from backend.movement_limitation_routes import router as movement_limitation_router
from backend.weight_entry_routes import router as weight_entry_router
from backend.weight_review_routes import router as weight_review_router
from backend.weight_entries import WeightProfileRequired
from backend.sleep_entries import SleepProfileRequired
from backend.sleep_entry_routes import router as sleep_entry_router
from backend.sleep_review_routes import router as sleep_review_router
from backend.weekly_evidence_routes import router as weekly_evidence_router
from backend.workout_log_entries import WorkoutLogProfileRequired
from backend.workout_log_routes import router as workout_log_router
from backend.workout_experiences import WorkoutExperienceProfileRequired
from backend.workout_experience_routes import router as workout_experience_router
from backend.plank_capability_routes import router as plank_capability_router
from backend.assisted_pullup_capability_routes import router as assisted_pullup_capability_router
from backend.goals import GoalProfileRequired
from backend.goal_routes import router as goal_router
from backend.rate_limits import AttemptLimiter
from backend.http_limits import HttpLimitsMiddleware

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@asynccontextmanager
async def lifespan(app):
    try:
        yield
    finally:
        close_database()


def create_app() -> FastAPI:
    app = FastAPI(
        title="TrainAI", version="0.1.0", debug=False, lifespan=lifespan,
        docs_url=None, redoc_url=None, openapi_url=None,
    )
    app.state.auth_slots = BoundedSemaphore(2)
    app.state.auth_attempts = AttemptLimiter()

    async def account_error(request, error):
        status = 422
        if isinstance(error, InvalidCredentials):
            status = 401
        elif isinstance(error, (UsernameUnavailable, GoalProfileRequired, WeightProfileRequired,
                                SleepProfileRequired, WorkoutLogProfileRequired, WorkoutExperienceProfileRequired)):
            status = 409
        return JSONResponse({"detail": str(error)}, status_code=status)

    for error_type in [InvalidAccountInput, InvalidCredentials, UsernameUnavailable, InvalidProfile, InvalidGoal, GoalProfileRequired, WeightProfileRequired, SleepProfileRequired, WorkoutLogProfileRequired, WorkoutExperienceProfileRequired, InvalidTrainingPreferences, InvalidMovementLimitations, InvalidWeightEntry, InvalidSleepEntry, InvalidWorkoutLog, InvalidWorkoutExperience, InvalidFoodPreferences, InvalidEnergyPreferences, InvalidPlankCapability, InvalidAssistedPullupCapability]:
        app.add_exception_handler(error_type, account_error)

    async def persistence_error(request, error):
        return JSONResponse(
            {"detail": "Account storage is unavailable. Try again after configuration is checked."},
            status_code=503,
        )

    app.add_exception_handler(InvalidMealLog, account_error)

    @app.exception_handler(MealProfileRequired)
    async def meal_profile_error(request, error):
        return JSONResponse({"detail": str(error)}, status_code=409)

    @app.exception_handler(MealNotFound)
    async def meal_not_found(request, error):
        return JSONResponse({"detail": "Meal report not found."}, status_code=404)

    for error_type in [DatabaseConfigurationError, SQLAlchemyError]:
        app.add_exception_handler(error_type, persistence_error)

    @app.exception_handler(ResponseValidationError)
    async def invalid_response(request, error):
        return JSONResponse({"detail": "The response could not be completed."}, status_code=500)

    app.add_middleware(HttpLimitsMiddleware)
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"]
    )

    @app.middleware("http")
    async def set_browser_policies(request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self'; font-src 'self'; connect-src 'self'; "
            "frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
        )
        return response

    app.mount(
        "/static", StaticFiles(directory=PROJECT_ROOT / "frontend" / "static"),
        name="static",
    )
    app.include_router(router)
    app.include_router(auth_router)
    app.include_router(account_pages_router)
    app.include_router(profile_router)
    app.include_router(goal_router)
    app.include_router(training_preference_router)
    app.include_router(movement_limitation_router)
    app.include_router(weight_entry_router)
    app.include_router(sleep_entry_router)
    app.include_router(sleep_review_router)
    app.include_router(weekly_evidence_router)
    app.include_router(workout_log_router)
    app.include_router(meal_log_router)
    app.include_router(meal_review_router)
    app.include_router(workout_review_router)
    app.include_router(workout_experience_router)
    app.include_router(plank_capability_router)
    app.include_router(assisted_pullup_capability_router)
    app.include_router(weight_review_router)
    app.include_router(food_preference_router)
    app.include_router(energy_preference_router)
    app.include_router(energy_estimate_router)
    app.include_router(calorie_preview_router)
    app.include_router(calorie_proposal_router)
    app.include_router(calorie_target_router)
    app.include_router(weekly_plan_router)
    app.include_router(weekly_plan_pages_router)
    return app


app = create_app()
