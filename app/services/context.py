from datetime import datetime, timezone

from app.config import DEFAULT_RECENT_EVENTS_LIMIT
from app.repositories import get_user_events
from app.models import SimpleEvent, UserContext
from app.services.aggregates import get_user_state_parsed
from app.services.patterns import detect_patterns, generate_session_summary, generate_suggested_help


async def build_user_context(user_id: str, limit: int = DEFAULT_RECENT_EVENTS_LIMIT) -> UserContext:
    state = await get_user_state_parsed(user_id)

    raw_events = await get_user_events(user_id, limit=limit)

    # Format events for LLM
    simple_events = []
    for e in raw_events:
        try:
            simple_events.append(SimpleEvent(
                timestamp=datetime.fromisoformat(e["timestamp"]),
                event_type=e["event_type"],
                semantic_label=e["semantic_label"],
                page_hierarchy=e.get("page_hierarchy"),
                element=e.get("element_tag")
            ))
        except Exception:
            continue

    nav_flow = state.get("navigation_flow", []) if state else []
    session_id = state.get("current_session_id") if state else None

    if session_id:
        session_summary = await generate_session_summary(session_id)
    else:
        session_summary = "No activity in current session"

    patterns = await detect_patterns(user_id)
    suggested_help = generate_suggested_help(patterns, nav_flow)

    return UserContext(
        user_id=user_id,
        session_id=session_id,
        recent_events=simple_events,
        last_session_summary=session_summary,
        navigation_flow=nav_flow,
        patterns=patterns,
        suggested_help=suggested_help,
        generated_at=datetime.now(timezone.utc)
    )


def format_context_for_llm(context: UserContext) -> str:
    lines = [f"## User Context for {context.user_id}"]
    lines.append("")

    if context.session_id:
        lines.append(f"**Current Session:** {context.session_id}")
        lines.append("")

    if context.last_session_summary:
        lines.append("### Session Summary")
        lines.append(context.last_session_summary)
        lines.append("")

    if context.navigation_flow:
        lines.append("### Navigation Flow")
        lines.append(" -> ".join(context.navigation_flow[-10:]))
        lines.append("")

    if context.patterns:
        lines.append("### Behavioral Patterns")
        for p in context.patterns[:5]:
            lines.append(f"- {p}")
        lines.append("")

    if context.suggested_help:
        lines.append("### Suggested Help")
        lines.append(context.suggested_help)
        lines.append("")

    if context.recent_events:
        lines.append("### Recent Activity")
        for e in context.recent_events[:10]:
            lines.append(f"- {e.semantic_label}")
        lines.append("")

    return "\n".join(lines)
