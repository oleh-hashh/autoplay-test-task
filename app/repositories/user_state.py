from datetime import datetime
from typing import Optional

from sqlalchemy import select

from app.models.tables import UserState
from app.models.database import async_session_factory


async def get_user_state(user_id: str) -> Optional[dict]:
    async with async_session_factory() as session:
        stmt = select(UserState).where(UserState.user_id == user_id)
        result = await session.execute(stmt)
        state = result.scalar_one_or_none()

        if state is None:
            return None

        return state.to_dict()


async def upsert_user_state(
    user_id: str,
    current_session_id: str,
    session_start_ts: datetime,
    page_visit_counts: str,
    navigation_flow: str,
    last_5_events: str,
    total_session_events: int,
    last_event_ts: datetime
) -> None:
    async with async_session_factory() as session:
        stmt = select(UserState).where(UserState.user_id == user_id)
        result = await session.execute(stmt)
        existing = result.scalar_one_or_none()

        if existing:
            existing.current_session_id = current_session_id
            existing.session_start_ts = session_start_ts
            existing.page_visit_counts = page_visit_counts
            existing.navigation_flow = navigation_flow
            existing.last_5_events = last_5_events
            existing.total_session_events = total_session_events
            existing.last_event_ts = last_event_ts
        else:
            new_state = UserState(
                user_id=user_id,
                current_session_id=current_session_id,
                session_start_ts=session_start_ts,
                page_visit_counts=page_visit_counts,
                navigation_flow=navigation_flow,
                last_5_events=last_5_events,
                total_session_events=total_session_events,
                last_event_ts=last_event_ts
            )
            session.add(new_state)

        await session.commit()
