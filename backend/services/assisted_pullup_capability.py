"""Validate a user's report of prior band-assisted pull-up experience."""

from dataclasses import dataclass


CAPABILITY_ANSWERS = (
    "prior_controlled_rep_reported",
    "no_prior_controlled_rep_reported",
    "unsure",
)


class InvalidAssistedPullupCapability(ValueError):
    """The answer is missing or outside the supported choices."""


@dataclass(frozen=True)
class AssistedPullupCapabilityDetails:
    answer: str


def validate_assisted_pullup_capability(answer: str) -> AssistedPullupCapabilityDetails:
    if type(answer) is not str or answer not in CAPABILITY_ANSWERS:
        raise InvalidAssistedPullupCapability("Choose one prior-experience answer.")
    return AssistedPullupCapabilityDetails(answer)
