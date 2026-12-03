import re
from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.errors import ERR_CLIENT_NOT_FOUND
from app.models.client import Client

_PHONE_RE = re.compile(r"^(?:\+7|7|8)(\d{10})$")

def normalize_phone(value: str) -> str:
    match = _PHONE_RE.fullmatch(value)
    if not match:
        raise ValueError("Некорректный номер телефона.")
    return "+7" + match.group(1)


async def get_client_or_404(db: AsyncSession, client_id: int, *, with_plan: bool = False, for_update: bool = False) -> Client:
    stmt = select(Client).where(Client.id == client_id)
    if with_plan:
        stmt = stmt.options(selectinload(Client.plan))
    if for_update:
        stmt = stmt.with_for_update()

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
    if client.date_start is None or today < client.date_start:
        return False
    if client.date_end is None or today > client.date_end:
        return False
    return client.visits_left is None or client.visits_left > 0



