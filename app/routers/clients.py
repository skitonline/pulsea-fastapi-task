from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientResponse

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("", response_model=list[ClientResponse])
async def get_list_clients(db: AsyncSession = Depends(get_db)):
    query  = await db.execute(select(Client))
    result = list(query.scalars().all())
    return result


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ClientResponse)
async def create_client(payload: ClientCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.scalar(select(Client).where(Client.phone == payload.phone))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)

    client = Client(**payload.model_dump())
    db.add(client)
    await db.commit()
    await db.refresh(client)
    return client
