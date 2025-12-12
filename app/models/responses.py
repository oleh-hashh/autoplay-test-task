from typing import Optional

from pydantic import BaseModel


class IngestResponse(BaseModel):
    status: str
    events_processed: int
    message: str
    user_ids: Optional[list[str]] = None
