import asyncio
import sys
import os
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

from api_twr_cln.app import app, get_db
from api_twr_cln.models import Base, User

TEST_DATABASE_URL = 'postgresql+asyncpg://admin:admin@db:5432/twitter_clone_test_db'

engine_test_db = create_async_engine(TEST_DATABASE_URL)
TestSessionLocal = sessionmaker(
    engine_test_db, expire_on_commit=False, class_=AsyncSession
)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db()


@pytest_asyncio.fixture
def db():
    Base.metadata.create_all(bind=engine_test_db)

    db = TestSessionLocal()
    yield db
    db.close()


def pytest_configure():
    # print("Current sys.path:")
    # print(sys.path)
    pass


@pytest_asyncio.fixture
async def prepare_database(session: AsyncSession):
    async with engine_test_db.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        users_data = [
            {"username": "First user", "api_key": "test"},
            {"username": "Second user", "api_key": "test2"},
            {"username": "Third user", "api_key": "test3"},
        ]
        for user_d in users_data:
            await create_user(session, **user_d)
    # async with engine_test_db.begin() as conn:
    #     await conn.run_sync(Base.metadata.drop_all)


async def create_user(session: AsyncSession, username: str, api_key: str):
    new_user = User(username=username, api_key=api_key)
    session.add(new_user)
    await session.commit()


@pytest_asyncio.fixture
def test_users():
    users_data = [
        {"username": "First user", "api_key": "test"},
        {"username": "Second user", "api_key": "test2"},
        {"username": "Third user", "api_key": "test3"},
    ]
    yield users_data


@pytest.fixture(scope="session")
def event_loop(request):
    """Create an instance of the default event loop for each test case"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def ac() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

