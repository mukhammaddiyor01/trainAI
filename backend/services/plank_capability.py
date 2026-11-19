"""Explicit functional self-report for the reviewed front-plank candidate."""

from dataclasses import dataclass


CAPABILITY_ANSWERS = (
    "can_hold_with_control",
    "cannot_hold",
    "pain_or_discomfort",
    "unsure",
)


class InvalidPlankCapability(ValueError):
    """The answer is missing or outside the supported choices."""


@dataclass(frozen=True)
class PlankCapabilityDetails:
    answer: str


def validate_plank_capability(answer: str) -> PlankCapabilityDetails:
    if type(answer) is not str or answer not in CAPABILITY_ANSWERS:
        raise InvalidPlankCapability("Choose how the 15-second front plank feels for you.")
    return PlankCapabilityDetails(answer)


def plank_capability_blockers(capability: PlankCapabilityDetails | None) -> tuple[str, ...]:
    """An affirmative self-report clears this input only, never suitability review."""
    if capability is None:
        return ("plank_capability_missing",)
    if type(capability) is not PlankCapabilityDetails:
        raise InvalidPlankCapability("A validated plank capability answer is required.")
    answer = validate_plank_capability(capability.answer).answer
    if answer == "can_hold_with_control":
        return ()
    return (f"plank_capability_{answer}",)
