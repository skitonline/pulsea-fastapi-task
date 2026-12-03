import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.database.database import Base, get_db
from app.database.initial_state import seed_data
from app.database.reset_db import clear_all_tables
from app.main import app
from app.models.plan import Plan

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
def db_engine(loop):
    engine = create_async_engine(TEST_DATABASE_URL)

    async def _create():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    loop.run_until_complete(_create())
    yield engine

    async def _drop():
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
        await engine.dispose()

    loop.run_until_complete(_drop())


@pytest.fixture(scope="function")
def db_session(db_engine, loop):
    factory = async_sessionmaker(
        db_engine, class_=AsyncSession, expire_on_commit=False
    )
    session = factory()
    yield session
    loop.run_until_complete(session.close())


@pytest.fixture(scope="function")
def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture
def seeded_plans(db_session, loop):
    async def _seed():
        await seed_data(db_session)
        return (await db_session.scalars(select(Plan))).all()

    plans = loop.run_until_complete(_seed())
    return {p.name: p for p in plans}


@pytest.fixture
def clean_db(db_session, loop):
    loop.run_until_complete(clear_all_tables(db_session))
    return db_session


@pytest.fixture
def created_client(client):
    resp = client.post("/clients", json={
        "name": "Alex",
        "phone": "+79991231212",
    })
    assert resp.status_code == 201
    return resp.json()
