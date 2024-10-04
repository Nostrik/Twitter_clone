import asyncio
import sys
import os
from typing import AsyncGenerator
import datetime
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from loguru import logger
from typing import List
from api_twr_cln.app import app, get_db, get_db_as
from api_twr_cln.models import Base, User
from api_twr_cln.handlers import users_data

logger.remove()
logger.add(sys.stderr, level="DEBUG", format="<green>{level}</green>:     <magenta>"
                                             "[ {function} ]</magenta> <yellow>{message}</yellow>", colorize=True)

TEST_DATABASE_URL = 'postgresql+asyncpg://admin:admin@db:5432/twitter_clone_test_db'

engine_test_db = create_async_engine(TEST_DATABASE_URL)
async_t_session = sessionmaker(
    engine_test_db, expire_on_commit=False, class_=AsyncSession
)


async def create_user(session: AsyncSession, users_data: List):
    users = []
    for user_data in users_data:
        db_user = User(
            username=user_data['username'],
            api_key=user_data['api_key'],
            created_at=datetime.datetime.now(),
        )
        users.append(db_user)
    session.add_all(users)
    await session.commit()
    for user in users:
        await session.refresh(user)
    logger.info("Create users..")


@pytest_asyncio.fixture(scope='session', autouse=True)
async def setup_test_db():
    async with engine_test_db.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        logger.info("Create all tables")
    async with get_db_as() as session:
        await create_user(session, users_data)
    yield
    # async with engine_test_db.begin() as conn:
    #     await conn.run_sync(Base.metadata.drop_all)


async def override_get_session():
    async with async_t_session() as session:
        yield session


app.dependency_overrides[get_db] = override_get_session


@pytest_asyncio.fixture(scope="session")  # Not working
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        logger.debug(f"client {c}")
        yield c


@pytest_asyncio.fixture(scope="session")  # Good
def client2():
    c = AsyncClient(transport=ASGITransport(app=app), base_url="http://test")
    yield c
