from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Base


async def clear_all_tables(session: AsyncSession) -> None:
    for table in reversed(Base.metadata.sorted_tables):
        await session.execute(delete(table))
    await session.commit()
