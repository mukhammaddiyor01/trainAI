"""Read and verify stored canonical plan content for historical comparisons."""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import math
import re

from backend.services.plan_content import (
    PLAN_CONTENT_FORMAT, PlanContentReview, PlannedDay, PlannedExercise, PlannedMeal, PlannedPortion,
)


@dataclass(frozen=True)
class PlanContentSnapshot:
    days: tuple[PlannedDay, ...]
    digest: str


def encode_plan_content(review: PlanContentReview) -> list[dict]:
    if type(review) is not PlanContentReview:
        raise ValueError("Provide a reviewed plan.")
    return json.loads(json.dumps([asdict(day) for day in review.days], allow_nan=False))


def decode_plan_snapshot(content: list[dict], expected_digest: str) -> PlanContentSnapshot:
    """Verify the stored format and fingerprint before reading historical content."""
    if type(content) is not list or len(content) != 7 or type(expected_digest) is not str:
        raise ValueError("Invalid stored plan content.")
    try:
        encoded = json.dumps({"format": PLAN_CONTENT_FORMAT, "days": content}, sort_keys=True,
                             separators=(",", ":"), allow_nan=False).encode("utf-8")
        if sha256(encoded).hexdigest() != expected_digest:
            raise ValueError("Stored plan content does not match its digest.")
        days = []
        for weekday, row in enumerate(content, 1):
            if type(row) is not dict or set(row) != {"weekday", "exercises", "meals"} or type(row["weekday"]) is not int or row["weekday"] != weekday:
                raise ValueError("Invalid stored day.")
            if type(row["exercises"]) is not list or len(row["exercises"]) > 1000:
                raise ValueError("Invalid stored exercises.")
            exercises = []
            for item in row["exercises"]:
                if (type(item) is not dict or set(item) != set(PlannedExercise.__dataclass_fields__)
                        or type(item["exercise_id"]) is not str or len(item["exercise_id"]) > 100
                        or type(item["sets"]) is not int or not 1 <= item["sets"] <= 20
                        or type(item["rest_seconds"]) is not int or not 1 <= item["rest_seconds"] <= 10800
                        or item["recovery"] != "non_consecutive_days"
                        or not ((type(item["repetitions"]) is int and 1 <= item["repetitions"] <= 100 and item["hold_seconds"] is None)
                                or (item["repetitions"] is None and type(item["hold_seconds"]) is int and 1 <= item["hold_seconds"] <= 600))):
                    raise ValueError("Invalid stored exercise.")
                exercises.append(PlannedExercise(**item))
            if len({item.exercise_id for item in exercises}) != len(exercises):
                raise ValueError("Duplicate stored exercise.")
            if type(row["meals"]) is not list or not 1 <= len(row["meals"]) <= 8:
                raise ValueError("Invalid stored meals.")
            meals = []
            for meal in row["meals"]:
                if (type(meal) is not dict or set(meal) != {"local_time", "portions"}
                        or type(meal["local_time"]) is not str
                        or re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", meal["local_time"]) is None
                        or type(meal["portions"]) is not list or not 1 <= len(meal["portions"]) <= 50):
                    raise ValueError("Invalid stored meal.")
                portions = []
                for portion in meal["portions"]:
                    if (type(portion) is not dict or set(portion) != {"food_id", "grams"}
                            or type(portion["food_id"]) is not str or len(portion["food_id"]) > 80
                            or type(portion["grams"]) not in (int, float)
                            or not 0 < portion["grams"] <= 10000 or not math.isfinite(portion["grams"])):
                        raise ValueError("Invalid stored portion.")
                    portions.append(PlannedPortion(**portion))
                if len({item.food_id for item in portions}) != len(portions):
                    raise ValueError("Duplicate stored portion.")
                meals.append(PlannedMeal(meal["local_time"], tuple(portions)))
            if len({item.local_time for item in meals}) != len(meals):
                raise ValueError("Duplicate stored meal.")
            days.append(PlannedDay(weekday, tuple(exercises), tuple(meals)))
    except (TypeError, KeyError, OverflowError, RecursionError):
        raise ValueError("Invalid stored plan content.") from None
    return PlanContentSnapshot(tuple(days), expected_digest)
