import json
from datetime import datetime
from typing import Optional

from app.repositories import get_user_state, upsert_user_state
from app.utils import extract_page_name


async def update_user_state(
    user_id: str,
    session_id: str,
    event_type: str,
    semantic_label: str,
    page_url: Optional[str],
    element_tag: Optional[str],
    timestamp: datetime,
    is_new_session: bool = False
):
    state = await get_user_state(user_id)

    if state is None or is_new_session:
        navigation_flow = []
        page_visit_counts = {}
        last_5_events = []
        total_session_events = 0
        session_start_ts = timestamp
    else:
        navigation_flow = json.loads(state.get("navigation_flow", "[]"))
        page_visit_counts = json.loads(state.get("page_visit_counts", "{}"))
        last_5_events = json.loads(state.get("last_5_events", "[]"))
        total_session_events = state.get("total_session_events", 0)
        session_start_ts = datetime.fromisoformat(state["session_start_ts"]) if state.get("session_start_ts") else timestamp

    if event_type in ("$pageview", "pageview"):
        page = extract_page_name(page_url or "")
        # Only add if different from last page (avoid duplicates from refreshes)
        if not navigation_flow or navigation_flow[-1] != page:
            navigation_flow.append(page)
        navigation_flow = navigation_flow[-20:]

        page_visit_counts[page] = page_visit_counts.get(page, 0) + 1

    event_summary = {
        "timestamp": timestamp.isoformat(),
        "event_type": event_type,
        "semantic_label": semantic_label,
        "page_url": page_url,
        "element": element_tag
    }
    last_5_events.insert(0, event_summary)
    last_5_events = last_5_events[:5]

    total_session_events += 1

    await upsert_user_state(
        user_id=user_id,
        current_session_id=session_id,
        session_start_ts=session_start_ts,
        page_visit_counts=json.dumps(page_visit_counts),
        navigation_flow=json.dumps(navigation_flow),
        last_5_events=json.dumps(last_5_events),
        total_session_events=total_session_events,
        last_event_ts=timestamp
    )


async def get_user_state_parsed(user_id: str) -> Optional[dict]:
    state = await get_user_state(user_id)
    if state is None:
        return None

    return {
        "user_id": state["user_id"],
        "current_session_id": state["current_session_id"],
        "session_start_ts": state["session_start_ts"],
        "page_visit_counts": json.loads(state.get("page_visit_counts", "{}")),
        "navigation_flow": json.loads(state.get("navigation_flow", "[]")),
        "last_5_events": json.loads(state.get("last_5_events", "[]")),
        "total_session_events": state.get("total_session_events", 0),
        "last_event_ts": state["last_event_ts"]
    }
