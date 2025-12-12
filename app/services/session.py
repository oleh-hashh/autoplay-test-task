import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app.config import SESSION_TIMEOUT_MINUTES
from app.repositories import get_last_event_for_user


@dataclass
class SessionInfo:
    session_id: str
    is_new: bool


def _normalize_datetime(dt: datetime) -> datetime:
    """Ensure datetime is timezone-aware (UTC) for consistent comparison."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


async def resolve_session(user_id: str, event_timestamp: datetime) -> SessionInfo:
    last_event = await get_last_event_for_user(user_id)

    if last_event is None:
        return SessionInfo(
            session_id=_generate_session_id(user_id),
            is_new=True
        )

    last_timestamp = datetime.fromisoformat(last_event["timestamp"])
    time_diff = _normalize_datetime(event_timestamp) - _normalize_datetime(last_timestamp)
    is_new = time_diff > timedelta(minutes=SESSION_TIMEOUT_MINUTES)

    if is_new:
        return SessionInfo(
            session_id=_generate_session_id(user_id),
            is_new=True
        )

    return SessionInfo(
        session_id=last_event["session_id"] or _generate_session_id(user_id),
        is_new=False
    )


def _generate_session_id(user_id: str) -> str:
    return f"session_{user_id}_{uuid.uuid4().hex[:8]}"
