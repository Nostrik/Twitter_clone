import asyncio
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from contextlib import asynccontextmanager
from typing import List
from datetime import datetime

from api_twr_cln.app import app, get_db
from api_twr_cln.database.base import Base
from api_twr_cln.models import User

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker


@pytest_asyncio.fixture(loop_scope="function")
async def async_db() -> AsyncSession:
    # CREATE DATABASE twitter_clone_test_db;
    DATABASE_URL_ = (
        "postgresql+asyncpg://admin:admin@db_test:5432/twitter_clone_test_db"
    )
    DATABASE_URL_L = (
        "postgresql+asyncpg://admin:admin@localhost:5432/twitter_clone_test_db"
    )
    engine = create_async_engine(DATABASE_URL_, echo=True)
    Base.metadata.bind = engine
    async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    # await asyncio.sleep(8)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        await session.begin()
        users_data = [
            {"username": "First user", "api_key": "test"},
            {"username": "Second user", "api_key": "test2"},
            {"username": "Third user", "api_key": "test3"},
        ]
        users = [
            User(
                username=user_data["username"],
                api_key=user_data["api_key"],
                created_at=datetime.utcnow(),
            )
            for user_data in users_data
        ]
        session.add_all(users)
        await session.commit()
        for user in users:
            await session.refresh(user)
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(loop_scope="function")
async def override_session(async_db):
    global app

    async def override_get_session():
        yield async_db

    app.dependency_overrides[get_db] = override_get_session
    yield


@pytest_asyncio.fixture(loop_scope="session")
async def async_client() -> AsyncClient:
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://127.0.0.1"
    ) as client:
        yield client


@pytest_asyncio.fixture(loop_scope="session")
async def tmp_file(tmp_path):
    dummy_file = tmp_path / "testimage.png"
    dummy_file.write_text("test")
    yield dummy_file
