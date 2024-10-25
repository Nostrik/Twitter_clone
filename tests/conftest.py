import pytest_asyncio
import pytest
from httpx import AsyncClient, ASGITransport

from api_twr_cln.app import app, get_db
from api_twr_cln.database.base import Base
from api_twr_cln.models import User

import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import sessionmaker

DATABASE_URL = 'postgresql+asyncpg://admin:admin@localhost:5433/twitter_clone_test_db'
engine = create_async_engine(DATABASE_URL)
async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


@pytest_asyncio.fixture(scope="session")
async def override_get_session() -> AsyncSession:
    async with async_session() as session:
        yield session


app.dependency_overrides[get_db] = override_get_session


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_database():  # RuntimeError: Cannot reuse already awaited coroutine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="session")
async def async_client() -> AsyncClient:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://localhost") as client:
        yield client
