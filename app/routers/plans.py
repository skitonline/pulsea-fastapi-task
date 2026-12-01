from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.plan import Plan
from app.schemas.plan import PlanResponse

router = APIRouter(prefix="/plans", tags=["plans"])

@router.get("", response_model=list[PlanResponse])
async def get_plan_list(db: AsyncSession = Depends(get_db)):
    query  = await db.execute(select(Plan))
    result = list(query.scalars().all())
    return result
