"""SQLModel table definitions for the PostHog Event Pipeline."""

import json
from datetime import datetime, timezone
from typing import Any, Optional

from sqlmodel import SQLModel, Field, Relationship


class RawEvent(SQLModel, table=True):
    """Raw PostHog events as received from webhooks."""

    __tablename__ = "raw_events"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    session_id: Optional[str] = None
    event_type: str
    element_tag: Optional[str] = None
    element_text: Optional[str] = None
    page_url: Optional[str] = None
    component: Optional[str] = None
    timestamp: datetime
    properties: str = Field(default="{}")
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)

    enriched_events: list["EnrichedEvent"] = Relationship(back_populates="raw_event")

    def get_properties(self) -> dict[str, Any]:
        """Parse JSON properties string to dict."""
        return json.loads(self.properties)


class EnrichedEvent(SQLModel, table=True):
    """Normalized events with semantic labels and page hierarchy."""

    __tablename__ = "enriched_events"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    session_id: str = Field(index=True)
    event_type: str
    semantic_label: str
    page_url: Optional[str] = None
    page_hierarchy: Optional[str] = None
    element_tag: Optional[str] = None
    element_text: Optional[str] = None
    timestamp: datetime
    properties: str = Field(default="{}")
    raw_event_id: Optional[int] = Field(default=None, foreign_key="raw_events.id")

    raw_event: Optional[RawEvent] = Relationship(back_populates="enriched_events")

    def get_properties(self) -> dict[str, Any]:
        """Parse JSON properties string to dict."""
        return json.loads(self.properties)

    def to_dict(self) -> dict:
        """Convert to dict for backward compatibility with existing code."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "event_type": self.event_type,
            "semantic_label": self.semantic_label,
            "page_url": self.page_url,
            "page_hierarchy": self.page_hierarchy,
            "element_tag": self.element_tag,
            "element_text": self.element_text,
            "timestamp": self.timestamp.replace(tzinfo=timezone.utc).isoformat() if self.timestamp else None,
            "properties": self.properties,
            "raw_event_id": self.raw_event_id,
        }


class UserPattern(SQLModel, table=True):
    """Detected user behavioral patterns."""

    __tablename__ = "user_patterns"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    pattern_type: str
    description: str
    count: int = Field(default=1)
    last_seen: datetime
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)


class UserState(SQLModel, table=True):
    """Current user session state for context building."""

    __tablename__ = "user_state"

    user_id: str = Field(primary_key=True)
    current_session_id: Optional[str] = None
    session_start_ts: Optional[datetime] = None
    page_visit_counts: str = Field(default="{}")
    navigation_flow: str = Field(default="[]")
    last_5_events: str = Field(default="[]")
    total_session_events: int = Field(default=0)
    last_event_ts: Optional[datetime] = None

    def to_dict(self) -> dict:
        """Convert to dict for backward compatibility."""
        return {
            "user_id": self.user_id,
            "current_session_id": self.current_session_id,
            "session_start_ts": self.session_start_ts.replace(tzinfo=timezone.utc).isoformat() if self.session_start_ts else None,
            "page_visit_counts": self.page_visit_counts,
            "navigation_flow": self.navigation_flow,
            "last_5_events": self.last_5_events,
            "total_session_events": self.total_session_events,
            "last_event_ts": self.last_event_ts.replace(tzinfo=timezone.utc).isoformat() if self.last_event_ts else None,
        }
