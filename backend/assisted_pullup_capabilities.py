"""Owner-scoped persistence for an explicit prior-experience self-report."""

from uuid import UUID

from sqlalchemy.dialects.postgresql import insert

from backend.database import lock_profile, session_scope
from backend.models import AssistedPullupCapability
from backend.services.assisted_pullup_capability import (
    AssistedPullupCapabilityDetails,
    validate_assisted_pullup_capability,
)


def read_assisted_pullup_capability(user_id: UUID) -> AssistedPullupCapabilityDetails | None:
    with session_scope() as session:
        row = session.get(AssistedPullupCapability, user_id)
        return None if row is None else validate_assisted_pullup_capability(row.answer)


def save_assisted_pullup_capability(
    user_id: UUID, details: AssistedPullupCapabilityDetails,
) -> AssistedPullupCapabilityDetails:
    if type(details) is not AssistedPullupCapabilityDetails:
        raise ValueError("A validated prior-experience answer is required.")
    details = validate_assisted_pullup_capability(details.answer)
    statement = insert(AssistedPullupCapability).values(user_id=user_id, answer=details.answer)
    statement = statement.on_conflict_do_update(
        index_elements=[AssistedPullupCapability.user_id], set_={"answer": details.answer},
    )
    with session_scope() as session:
        lock_profile(session, user_id)
        session.execute(statement)
    return details
