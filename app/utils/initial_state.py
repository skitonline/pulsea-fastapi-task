from sqlalchemy.ext.asyncio import AsyncSession

from app.models.plan import Plan

PLANS = [
    {"name": "Разовое", "visits_count": 1, "duration_days": 7, "price": 1000},
    {"name": "8 занятий", "visits_count": 8, "duration_days": 30, "price": 6000},
    {"name": "Безлимит", "visits_count": None, "duration_days": 30, "price": 9000}
]

async def seed_data(session: AsyncSession):
    session.add_all([Plan(**data) for data in PLANS])
    await session.commit()
