import json
from datetime import datetime
from typing import Any, Optional

from sqlalchemy import select

from app.models.tables import EnrichedEvent
from app.models.database import async_session_factory


async def insert_enriched_event(
    user_id: str,
    session_id: str,
    event_type: str,
    semantic_label: str,
    timestamp: datetime,
    properties: dict[str, Any],
    raw_event_id: int,
    page_url: Optional[str] = None,
    page_hierarchy: Optional[str] = None,
    element_tag: Optional[str] = None,
    element_text: Optional[str] = None
) -> int:
    async with async_session_factory() as session:
        enriched_event = EnrichedEvent(
            user_id=user_id,
            session_id=session_id,
            event_type=event_type,
            semantic_label=semantic_label,
            page_url=page_url,
            page_hierarchy=page_hierarchy,
            element_tag=element_tag,
            element_text=element_text,
            timestamp=timestamp,
            properties=json.dumps(properties),
            raw_event_id=raw_event_id
        )
        session.add(enriched_event)
        await session.commit()
        await session.refresh(enriched_event)
        return enriched_event.id


async def get_user_events(user_id: str, limit: int = 20) -> list[dict]:
    async with async_session_factory() as session:
        stmt = (
            select(EnrichedEvent)
            .where(EnrichedEvent.user_id == user_id)
            .order_by(EnrichedEvent.timestamp.desc())
            .limit(limit)
        )
        result = await session.execute(stmt)
        events = result.scalars().all()
        return [event.to_dict() for event in events]


async def get_session_events(session_id: str) -> list[dict]:
    async with async_session_factory() as session:
        stmt = (
            select(EnrichedEvent)
            .where(EnrichedEvent.session_id == session_id)
            .order_by(EnrichedEvent.timestamp.asc())
        )
        result = await session.execute(stmt)
        events = result.scalars().all()
        return [event.to_dict() for event in events]
