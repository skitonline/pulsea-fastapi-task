import re
from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.client import Client

ERR_CLIENT_NOT_FOUND = "Клиент не найден"
ERR_PLAN_NOT_FOUND = "Тариф не найден"
ERR_NO_ACTIVE_PLAN = "Нет активного абонимента"
ERR_PLAN_ALREADY_EXISTS = "Клиент уже имеет абонимент"
ERR_PHONE_TAKEN = "Номер телефона занят"

_PHONE_RE = re.compile(r"^(?:\+7|7|8)(\d{10})$")

def normalize_phone(value: str) -> str:
    match = _PHONE_RE.fullmatch(value)
    if not match:
        raise ValueError("Некорректный номер телефона.")
    return "+7" + match.group(1)


async def get_client_or_404(
    db: AsyncSession, client_id: int, *, with_plan: bool = False
) -> Client:
    stmt = select(Client).where(Client.id == client_id)
    if with_plan:
        stmt = stmt.options(selectinload(Client.plan))

    client = await db.scalar(stmt)
    if client is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, ERR_CLIENT_NOT_FOUND)
    return client


def reset_plan(client: Client) -> None:
    client.plan_id = None
    client.date_start = None
    client.date_end = None
    client.visits_left = 0


def is_plan_active(client: Client, today: date) -> bool:
    if client.plan_id is None:
        return False
    if today > client.date_end:
        return False
    return client.visits_left is None or client.visits_left > 0



