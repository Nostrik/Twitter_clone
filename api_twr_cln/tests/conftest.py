import asyncio
import sys
import os
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from loguru import logger

from api_twr_cln.app import app, get_db
from api_twr_cln.models import Base, User

logger.remove()
logger.add(sys.stderr, level="DEBUG", format="<green>{level}</green>:     <magenta>"
                                             "[ {function} ]</magenta> <yellow>{message}</yellow>", colorize=True)

TEST_DATABASE_URL = 'postgresql+asyncpg://admin:admin@db:5432/twitter_clone_test_db'

engine_test_db = create_async_engine(TEST_DATABASE_URL)
async_t_session = sessionmaker(
    engine_test_db, expire_on_commit=False, class_=AsyncSession
)


@pytest.fixture(scope='function')
async def override_get_session():
    async with async_t_session() as session:
        yield session


app.dependency_overrides[get_db] = override_get_session


@pytest.fixture(scope='session', autouse=True)
async def setup_test_db():
    async with engine_test_db.bedin() as conn:
        await conn.run_sync(Base.metasata.create_all)
    yield
    async with engine_test_db.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    async with async_t_session() as t_session:
        await t_session.close()
    await engine_test_db.dispose()


@pytest.fixture(scope='function')
async def client():
    async with AsyncClient(transport=ASGITransport(app=app)) as c:
        assert isinstance(c, AsyncClient), "Client is not Async Client"
        logger.debug(f"client {c}")
        yield c
