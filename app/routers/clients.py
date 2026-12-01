from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.client import Client
from app.models.plan import Plan
from app.models.visit import Visit
from app.schemas.client import ClientAddPlan, ClientCreate, ClientResponse
from app.schemas.visit import VisitResponse

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("", response_model=list[ClientResponse])
async def get_list_clients(db: AsyncSession = Depends(get_db)):
    query  = await db.execute(select(Client))
    return list(query.scalars().all())


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ClientResponse)
async def create_client(payload: ClientCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.scalar(select(Client).where(Client.phone == payload.phone))
    if existing is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, 'Номер телефона занят')

    client = Client(**payload.model_dump())
    db.add(client)
    await db.commit()
    await db.refresh(client)
    return client


@router.get("/{id}", response_model=ClientResponse)
async def get_client(id: int, db: AsyncSession = Depends(get_db)):
    query = await db.execute(
        select(Client)
        .options(selectinload(Client.plan))
        .where(Client.id == id)
    )
    client = query.scalar_one_or_none()

    if client is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, 'Клиент не найден')
    return client


@router.post(
        "/{id}/memberships", 
        response_model=ClientResponse, 
        status_code=status.HTTP_201_CREATED
)
async def add_plan_for_client(
    id: int, payload: ClientAddPlan, db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Client).where(Client.id == id))
    client = result.scalar_one_or_none()
    if client is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Клиент не найден")

    result = await db.execute(select(Plan).where(Plan.id == payload.plan_id))
    plan = result.scalar_one_or_none()
    if plan is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Тариф не найден")

    if client.plan_id is not None and client.date_end and client.date_end >= date.today():
        raise HTTPException(status.HTTP_409_CONFLICT, "Клиент уже имеет абонимент")

    start = date.today()
    client.plan_id = plan.id
    client.date_start = start
    client.date_end = start + timedelta(days=plan.duration_days)
    client.visits_left = plan.visits_count

    await db.commit()
    await db.refresh(client, attribute_names=["plan"])

    return client


@router.post("/{id}/visits", status_code=status.HTTP_201_CREATED)
async def create_visit(id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Client).where(Client.id == id))
    client = result.scalar_one_or_none()
    if client is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Клиент не найден")

    now_date = date.today()
    if client.visits_left < 1 or now_date > client.date_end:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Нет активного абонимента")

    client.visits_left -= 1

    visit = Visit(client_id=client.id, plan_id=client.plan_id, date_visit=now_date)
    db.add(visit)
    await db.commit()
    await db.refresh(client)

    return {"Осталось занятий": client.visits_left}


@router.get("/{id}/visits")
async def get_visits(id: int, db: AsyncSession = Depends(get_db)) -> dict:
    result = await db.execute(
        select(Visit.date_visit)
        .where(Visit.client_id == id)
        .order_by(Visit.date_visit.desc())
    )
    return {'Даты посещения': list(result.scalars().all())}

    