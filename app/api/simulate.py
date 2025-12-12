"""Simulation API endpoints for testing."""

from fastapi import APIRouter, Query

from app.models import IngestResponse
from app.services.ingestion import ingest_batch
from mock_data.sample_events import (
    generate_test_data,
    generate_user_session,
    generate_checkout_abandonment_journey,
)

router = APIRouter(prefix="/simulate", tags=["simulation"])


@router.post("/generate", response_model=IngestResponse)
async def generate_mock_data(
    num_users: int = Query(default=5, ge=1, le=20, description="Number of users to simulate"),
    sessions_per_user: int = Query(default=3, ge=1, le=10, description="Sessions per user")
):
    events = generate_test_data(num_users=num_users, sessions_per_user=sessions_per_user)
    user_ids = list(set(event.distinct_id for event in events))
    count = await ingest_batch(events)

    return IngestResponse(
        status="success",
        events_processed=count,
        message=f"Generated {count} mock events for {num_users} users",
        user_ids=user_ids
    )


@router.post("/user/{user_id}/session", response_model=IngestResponse)
async def generate_user_session_data(user_id: str):
    events = generate_user_session(user_id)
    count = await ingest_batch(events)

    return IngestResponse(
        status="success",
        events_processed=count,
        message=f"Generated session with {count} events for user {user_id}",
        user_ids=[user_id]
    )


@router.post("/user/{user_id}/checkout-abandonment", response_model=IngestResponse)
async def generate_checkout_abandonment(user_id: str):
    events = generate_checkout_abandonment_journey(user_id)
    count = await ingest_batch(events)

    return IngestResponse(
        status="success",
        events_processed=count,
        message=f"Generated checkout abandonment pattern with {count} events for user {user_id}",
        user_ids=[user_id]
    )


