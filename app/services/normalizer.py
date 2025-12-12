from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional

from app.repositories import insert_raw_event, insert_enriched_event
from app.services.session import resolve_session
from app.services.enricher import generate_semantic_label, extract_page_hierarchy


@dataclass
class NormalizedEvent:
    enriched_id: int
    session_id: str
    event_type: str
    semantic_label: str
    page_url: Optional[str]
    element_tag: Optional[str]
    is_new_session: bool


async def normalize_and_store_event(
    user_id: str,
    event_type: str,
    timestamp: datetime,
    properties: dict[str, Any]
) -> NormalizedEvent:
    element_tag = properties.get("$element_tag")
    element_text = properties.get("$element_text")
    page_url = properties.get("$current_url") or properties.get("$pathname")
    component = properties.get("$component")

    session_info = await resolve_session(user_id, timestamp)
    session_id = session_info.session_id
    new_session = session_info.is_new

    raw_event_id = await insert_raw_event(
        user_id=user_id,
        event_type=event_type,
        timestamp=timestamp,
        properties=properties,
        session_id=session_id,
        element_tag=element_tag,
        element_text=element_text,
        page_url=page_url,
        component=component
    )

    semantic_label = generate_semantic_label(
        event_type=event_type,
        element_tag=element_tag,
        element_text=element_text,
        page_url=page_url,
        properties=properties
    )

    page_hierarchy = extract_page_hierarchy(page_url or "", properties)

    enriched_event_id = await insert_enriched_event(
        user_id=user_id,
        session_id=session_id,
        event_type=event_type,
        semantic_label=semantic_label,
        timestamp=timestamp,
        properties=properties,
        raw_event_id=raw_event_id,
        page_url=page_url,
        page_hierarchy=page_hierarchy,
        element_tag=element_tag,
        element_text=element_text
    )

    return NormalizedEvent(
        enriched_id=enriched_event_id,
        session_id=session_id,
        event_type=event_type,
        semantic_label=semantic_label,
        page_url=page_url,
        element_tag=element_tag,
        is_new_session=new_session
    )
