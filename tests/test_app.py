import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.sql import text
from sqlalchemy.future import select

from api_twr_cln.models import User
from api_twr_cln.app import app
from api_twr_cln.handlers import get_user_by_api_key
from tests.conftest import async_session

#
# asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
#
#
# async def test_root(async_client):
#     response = await async_client.get("/")
#     assert response.status_code == 200
#     assert response.json() == {"Hello": "FastAPI"}
#
#
# async def test_connect_db():
#     async with async_session() as session:
#         result = await session.execute(text("SELECT 1"))
#         assert result.scalar() == 1


async def test_root(async_client):
    response = await async_client.get("/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "FastAPI"}


async def test_connect_db():
    async with async_session() as session:
        result = await session.execute(text("SELECT 1"))
        assert result.scalar() == 1


# async def test_get_user_by_api_key():
#     result = await get_user_by_api_key("1")

