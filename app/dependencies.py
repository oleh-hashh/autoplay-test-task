from app.models.database import Database


async def get_database() -> Database:
    return await Database.get_instance()
