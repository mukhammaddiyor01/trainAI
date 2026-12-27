"""Owner-scoped persistence for the explicit front-plank capability answer."""

from uuid import UUID

from sqlalchemy.dialects.postgresql import insert

from backend.database import lock_profile, session_scope
from backend.models import PlankCapability
from backend.services.plank_capability import PlankCapabilityDetails, validate_plank_capability


def read_plank_capability(user_id: UUID) -> PlankCapabilityDetails | None:
    with session_scope() as session:
        row = session.get(PlankCapability, user_id)
        return None if row is None else validate_plank_capability(row.answer)


def save_plank_capability(user_id: UUID, details: PlankCapabilityDetails) -> PlankCapabilityDetails:
    if type(details) is not PlankCapabilityDetails:
        raise ValueError("A validated plank capability answer is required.")
    details = validate_plank_capability(details.answer)
    statement = insert(PlankCapability).values(user_id=user_id, answer=details.answer)
    statement = statement.on_conflict_do_update(
        index_elements=[PlankCapability.user_id], set_={"answer": details.answer},
    )
    with session_scope() as session:
        lock_profile(session, user_id)
        session.execute(statement)
    return details
