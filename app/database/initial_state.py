from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.plan import Plan

PLANS = [
    {"name": "Разовое", "visits_count": 1, "duration_days": 7, "price": 1000},
    {"name": "8 занятий", "visits_count": 8, "duration_days": 30, "price": 6000},
    {"name": "Безлимит", "visits_count": None, "duration_days": 30, "price": 9000}
]

async def seed_data(session: AsyncSession):
    existing_names = set((await session.scalars(select(Plan.name))).all())
    new_plans = [Plan(**data) for data in PLANS if data["name"] not in existing_names]
    if new_plans:
        session.add_all(new_plans)
        await session.commit()
