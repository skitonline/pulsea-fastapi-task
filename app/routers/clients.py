from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database.database import get_db
from app.errors import (
    ERR_CLIENT_NOT_FOUND,
    ERR_NO_ACTIVE_PLAN,
    ERR_PHONE_TAKEN,
    ERR_PLAN_ALREADY_EXISTS,
    ERR_PLAN_NOT_FOUND,
)
from app.models.client import Client
from app.models.plan import Plan
from app.models.visit import Visit
from app.schemas.client import ClientAddPlan, ClientCreate, ClientResponse, PhoneStr
from app.schemas.visit import VisitDatesResponse, VisitLeftResponse
from app.utils.clients_api_helpers import get_client_or_404, is_plan_active, reset_plan

router = APIRouter(prefix="/clients", tags=["Клиенты"])


@router.get("/all", response_model=list[ClientResponse], summary="Получить всех клиентов")
async def get_all_clients(db: AsyncSession = Depends(get_db)):
    result = await db.scalars(select(Client).options(selectinload(Client.plan)))
    return result.all()


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ClientResponse, summary="Добавить клиента")
async def create_client(payload: ClientCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.scalar(select(Client).where(Client.phone == payload.phone))
    if existing is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, ERR_PHONE_TAKEN)

    client = Client(**payload.model_dump())
    db.add(client)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, ERR_PHONE_TAKEN) from None

    await db.refresh(client, attribute_names=["plan"])
    return client


@router.get("/{id}", response_model=ClientResponse, summary="Получить клиента по ID")
async def get_client_by_id(id: Annotated[int, Path(gt=0)], db: AsyncSession = Depends(get_db)):
    return await get_client_or_404(db, id, with_plan=True)


@router.post(
    "/{id}/memberships",
    response_model=ClientResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Добавить абонимент клиенту",
)
async def add_plan_for_client(
    id: Annotated[int, Path(gt=0)],
    payload: ClientAddPlan,
    db: AsyncSession = Depends(get_db),
):
    client = await get_client_or_404(db, id, for_update=True)

    plan = await db.scalar(select(Plan).where(Plan.id == payload.plan_id))
    if plan is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, ERR_PLAN_NOT_FOUND)

    if is_plan_active(client, date.today()):
        raise HTTPException(status.HTTP_409_CONFLICT, ERR_PLAN_ALREADY_EXISTS)

    start = date.today()
    client.plan_id = plan.id
    client.date_start = start
    client.date_end = start + timedelta(days=plan.duration_days)
    client.visits_left = plan.visits_count

    await db.commit()
    await db.refresh(client, attribute_names=["plan"])
    return client

@router.post(
    "/{id}/visits",
    status_code=status.HTTP_201_CREATED,
    response_model=VisitLeftResponse,
    summary="Списать посещение",
)
async def create_visit(id: Annotated[int, Path(gt=0)], db: AsyncSession = Depends(get_db)):
    client = await get_client_or_404(db, id, for_update=True)

    today = date.today()

    if not is_plan_active(client, today):
        if client.plan_id is not None:
            reset_plan(client)
            await db.commit()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, ERR_NO_ACTIVE_PLAN)

    if client.visits_left is not None:
        if client.visits_left <= 0:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, ERR_NO_ACTIVE_PLAN)
        client.visits_left -= 1

    db.add(Visit(client_id=client.id, plan_id=client.plan_id, date_visit=today))
    await db.commit()
    await db.refresh(client)

    return VisitLeftResponse(visits_left=client.visits_left)


@router.get("/{id}/visits", response_model=VisitDatesResponse, summary="Получить список дат посещений клиента")
async def get_visits(id: Annotated[int, Path(gt=0)], db: AsyncSession = Depends(get_db)) -> dict:
    client = await get_client_or_404(db, id)

    result = await db.execute(
        select(Visit.date_visit)
        .where(Visit.client_id == id)
        .order_by(Visit.date_visit.desc())
    )

    return VisitDatesResponse(
        client_name=client.name,
        visit_dates=list(result.scalars().all()),
    )


@router.get("", response_model=ClientResponse, summary="Получить клиента по номеру телефона")
async def get_client_by_phone(phone: Annotated[PhoneStr, Query()], db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Client)
        .where(Client.phone == phone)
        .options(selectinload(Client.plan))
    )
    client = result.scalar_one_or_none()
    if client is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, ERR_CLIENT_NOT_FOUND)
    return client


