import json
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import select

from app.models.tables import RawEvent
from app.models.database import async_session_factory


async def insert_raw_event(
    user_id: str,
    event_type: str,
    timestamp: datetime,
    properties: dict[str, Any],
    session_id: Optional[str] = None,
    element_tag: Optional[str] = None,
    element_text: Optional[str] = None,
    page_url: Optional[str] = None,
    component: Optional[str] = None
) -> int:
    async with async_session_factory() as session:
        raw_event = RawEvent(
            user_id=user_id,
            session_id=session_id,
            event_type=event_type,
            element_tag=element_tag,
            element_text=element_text,
            page_url=page_url,
            component=component,
            timestamp=timestamp,
            properties=json.dumps(properties)
        )
        session.add(raw_event)
        await session.commit()
        await session.refresh(raw_event)
        return raw_event.id


async def get_last_event_for_user(user_id: str) -> Optional[dict]:
    async with async_session_factory() as session:
        stmt = (
            select(RawEvent)
            .where(RawEvent.user_id == user_id)
            .order_by(RawEvent.timestamp.desc())
            .limit(1)
        )
        result = await session.execute(stmt)
        raw_event = result.scalar_one_or_none()

        if raw_event is None:
            return None

        return {
            "id": raw_event.id,
            "user_id": raw_event.user_id,
            "session_id": raw_event.session_id,
            "event_type": raw_event.event_type,
            "element_tag": raw_event.element_tag,
            "element_text": raw_event.element_text,
            "page_url": raw_event.page_url,
            "component": raw_event.component,
            "timestamp": raw_event.timestamp.replace(tzinfo=timezone.utc).isoformat() if raw_event.timestamp else None,
            "properties": raw_event.properties,
            "created_at": raw_event.created_at.replace(tzinfo=timezone.utc).isoformat() if raw_event.created_at else None,
        }
