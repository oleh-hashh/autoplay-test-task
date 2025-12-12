"""Event ingestion service."""

from app.models import PostHogEvent
from app.services.normalizer import normalize_and_store_event
from app.services.aggregates import update_user_state
from app.services.patterns import detect_patterns
from app.utils import parse_posthog_timestamp


async def ingest_event(event: PostHogEvent) -> int:
    timestamp = parse_posthog_timestamp(event.timestamp)

    normalized = await normalize_and_store_event(
        user_id=event.distinct_id,
        event_type=event.event,
        timestamp=timestamp,
        properties=event.properties
    )

    await update_user_state(
        user_id=event.distinct_id,
        session_id=normalized.session_id,
        event_type=normalized.event_type,
        semantic_label=normalized.semantic_label,
        page_url=normalized.page_url,
        element_tag=normalized.element_tag,
        timestamp=timestamp,
        is_new_session=normalized.is_new_session
    )

    await detect_patterns(event.distinct_id)

    return normalized.enriched_id


async def ingest_batch(events: list[PostHogEvent]) -> int:
    count = 0
    for event in events:
        await ingest_event(event)
        count += 1
    return count
