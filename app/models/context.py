from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class SimpleEvent(BaseModel):
    timestamp: datetime
    event_type: str
    semantic_label: str
    page_hierarchy: Optional[str] = None
    element: Optional[str] = None


class UserContext(BaseModel):
    user_id: str
    session_id: Optional[str] = None
    recent_events: list[SimpleEvent]
    last_session_summary: str
    navigation_flow: list[str]
    patterns: list[str]
    suggested_help: str
    generated_at: datetime
