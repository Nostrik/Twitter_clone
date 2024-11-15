import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from contextlib import asynccontextmanager
from typing import List

from api_twr_cln.app import app, get_db
from api_twr_cln.database.base import Base
from api_twr_cln.models import User

import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

DATABASE_URL = 'postgresql+asyncpg://admin:admin@localhost:5433/twitter_clone_test_db'
engine = create_async_engine(DATABASE_URL)
Base.metadata.bind = engine

DATABASE_URL = 'postgresql+asyncpg://admin:admin@localhost:5433/twitter_clone_test_db'
engine = create_async_engine(DATABASE_URL)
async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def override_get_session():
    async with async_session() as session:
        yield session


app.dependency_overrides[get_db] = override_get_session


@pytest_asyncio.fixture(scope="function")
async def async_db() -> AsyncSession:
    DATABASE_URL = 'postgresql+asyncpg://admin:admin@localhost:5433/twitter_clone_test_db'
    engine = create_async_engine(DATABASE_URL)
    async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with async_session() as session:
        await session.begin()
        yield session
        await session.close()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="session")
async def async_client() -> AsyncClient:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://localhost") as client:
        yield client
