from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Base, async_session_maker, engine, get_db
from app.routers import clients, plans
from app.utils.after_stopping_state import clear_all_tables
from app.utils.initial_state import seed_data


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_maker() as session:
        await seed_data(session)

    yield
    await engine.dispose()

app = FastAPI(lifespan=lifespan)
app.include_router(clients.router)
app.include_router(plans.router)

@app.post("/admin/clear-db", tags=["Работа с БД"], summary="Очистить БД")
async def clear_db(session: AsyncSession = Depends(get_db)):
    await clear_all_tables(session)
    await seed_data(session)
    return {"status": "DB cleared"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


