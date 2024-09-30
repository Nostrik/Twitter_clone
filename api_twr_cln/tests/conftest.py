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


@pytest_asyncio.fixture(scope="module")
async def setup_db():
    async with engine_test_db.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        users_data = [
            {"username": "First user", "api_key": "test"},
            {"username": "Second user", "api_key": "test2"},
            {"username": "Third user", "api_key": "test3"},
        ]
        async with AsyncSession(conn) as session:
            test_users = []
            for user in users_data:
                test_users.append(User(username=user['username'], api_key=user['api_key']))
            session.add_all(test_users)
            await session.commit()
        yield
    # async with engine_test_db.begin() as conn:
    #     await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client(setup_db) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
