import pytest_asyncio
from httpx import AsyncClient, ASGITransport

from api_twr_cln.app import app, get_db
from api_twr_cln.database.base import Base

from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import sessionmaker
from contextlib import asynccontextmanager

DATABASE_URL_TEST = 'postgresql+asyncpg://admin:admin@db_test:5432/postgres'
test_engine = create_async_engine(DATABASE_URL_TEST)

async_session = sessionmaker(
    test_engine, expire_on_commit=False, class_=AsyncSession
)


@pytest_asyncio.fixture(scope="session")
async def override_get_db() -> AsyncSession:
    async with async_session() as session:
        yield session
#
#
# @pytest_asyncio.fixture(scope="session")
# @asynccontextmanager
# async def get_test_db_as() -> AsyncSession:
#     async with async_session() as session:
#         yield session
#
#
app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(scope="session")
async def async_client() -> AsyncClient:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://localhost") as client:
        yield client


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)


# @pytest_asyncio.fixture(scope="session", autouse=True)
# async def create_user(get_test_db_as):
#     users_data = [
#         {"username": "First user", "api_key": "test"},
#         {"username": "Second user", "api_key": "test2"},
#         {"username": "Third user", "api_key": "test3"},
#     ]
#     users = []
#     async with get_test_db_as() as session:
#         for user_data in users_data:
#             db_user = User(
#                 username=user_data["username"],
#                 api_key=user_data["api_key"],
#                 created_at=datetime.datetime.now(),
#             )
#             users.append(db_user)
#
#     session.add_all(users)
#     await session.commit()
#     for user in users:
#         await session.refresh(user)
