from sqlalchemy.ext.asyncio import AsyncSession

from app.models.plan import Plan

PLANS = [
    {"name": "Разовое", "amount": 1, "day": 7, "price": 1000},
    {"name": "8 занятий", "amount": 8, "day": 7, "price": 6000},
    {"name": "Безлимит", "amount": None, "day": 7, "price": 9000}
]

async def seed_data(session: AsyncSession):
    session.add_all([Plan(**data) for data in PLANS])
    await session.commit()
