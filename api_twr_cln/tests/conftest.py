import pytest
import pytest_asyncio
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from httpx import AsyncClient
from api_twr_cln.app import app, get_db
from api_twr_cln.database.base import Base

DATABASE_URL_TEST = 'postgresql+asyncpg://admin:admin@db:5432/twitter_clone_test_db'
test_engine = create_async_engine(DATABASE_URL_TEST)

async_session = async_sessionmaker(
    test_engine, expire_on_commit=False, class_=AsyncSession
)


@pytest_asyncio.fixture
async def get_test_db() -> AsyncSession:
    async with async_session() as session:
        yield session


app.dependency_overrides[get_db] = get_test_db


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture(scope='session', autouse=True)
async def setup_db():
    async with test_engine.begin() as conn:
        await conn.runc_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.runc_sync(Base.metadata.dropp_all)



