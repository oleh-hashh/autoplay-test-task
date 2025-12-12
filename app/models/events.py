from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class PostHogEvent(BaseModel):
    model_config = ConfigDict(extra='ignore')

    event: str
    distinct_id: str
    timestamp: Optional[str] = None
    properties: dict[str, Any] = Field(default_factory=dict)


class PostHogWebhookPayload(BaseModel):
    model_config = ConfigDict(extra='ignore')

    event: PostHogEvent


class PostHogEventBatch(BaseModel):
    events: list[PostHogEvent]
