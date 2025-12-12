from fastapi import APIRouter, HTTPException

from app.models import PostHogEventBatch, PostHogWebhookPayload, IngestResponse
from app.services.ingestion import ingest_event, ingest_batch

router = APIRouter(prefix="/ingest", tags=["ingestion"])


@router.post("", response_model=IngestResponse)
async def ingest_webhook(payload: PostHogWebhookPayload):
    try:
        event_id = await ingest_event(payload.event)
        return IngestResponse(
            status="success",
            events_processed=1,
            message=f"Event processed successfully. ID: {event_id}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch", response_model=IngestResponse)
async def ingest_event_batch(batch: PostHogEventBatch):
    try:
        count = await ingest_batch(batch.events)
        return IngestResponse(
            status="success",
            events_processed=count,
            message=f"Batch processed successfully. {count} events ingested."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
