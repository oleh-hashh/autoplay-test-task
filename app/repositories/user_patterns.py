from datetime import datetime

from sqlalchemy import select, and_

from app.models.tables import UserPattern
from app.models.database import async_session_factory


async def upsert_pattern(
    user_id: str,
    pattern_type: str,
    description: str,
    last_seen: datetime
) -> None:
    async with async_session_factory() as session:
        stmt = select(UserPattern).where(
            and_(
                UserPattern.user_id == user_id,
                UserPattern.pattern_type == pattern_type,
                UserPattern.description == description
            )
        )
        result = await session.execute(stmt)
        existing = result.scalar_one_or_none()

        if existing:
            existing.count += 1
            existing.last_seen = last_seen
        else:
            new_pattern = UserPattern(
                user_id=user_id,
                pattern_type=pattern_type,
                description=description,
                count=1,
                last_seen=last_seen
            )
            session.add(new_pattern)

        await session.commit()
