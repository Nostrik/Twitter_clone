import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.sql import text
from api_twr_cln.app import app

asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


@pytest.mark.asyncio
async def test_root(async_client):
    response = await async_client.get("/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "FastAPI"}


@pytest.mark.asyncio
async def test_connect_db(override_get_session):
    db_session = override_get_session
    async with db_session.begin():
        result = await db_session.execute(text("SELECT 1"))
        assert result.scalar() == 1
