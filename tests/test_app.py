import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.sql import text
from sqlalchemy.future import select
from datetime import datetime

from api_twr_cln.models import User
from api_twr_cln.app import app
from api_twr_cln.handlers import get_user_by_api_key, create_user_with_api_key
from tests.conftest import async_session

import logging
logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

#
# asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


async def test_root(async_client):
    response = await async_client.get("/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "FastAPI"}


async def test_connect_db():
    async with async_session() as session:
        result = await session.execute(text("SELECT 1"))
        assert result.scalar() == 1


# async def test_create_user():
#     users_data = [
#         {"username": "First user", "api_key": "test"},
#         {"username": "Second user", "api_key": "test2"},
#         {"username": "Third user", "api_key": "test3"},
#     ]
#     async with async_session() as session:
#         async with session.begin():
#             db_user = User(username=users_data[0]["username"], api_key=users_data[0]["api_key"], created_at=datetime.utcnow())
#             session.add(db_user)
#             await session.commit()
#             await session.refresh(db_user)
