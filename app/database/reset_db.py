from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.database import Base

SEED_TABLES = {"plans"}

async def clear_all_tables(session: AsyncSession) -> None:
    for table in reversed(Base.metadata.sorted_tables):
        if table.name in SEED_TABLES:
            continue
        await session.execute(delete(table))
    await session.commit()
