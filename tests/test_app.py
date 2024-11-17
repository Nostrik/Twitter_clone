import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.sql import text
from sqlalchemy.future import select
from datetime import datetime

from api_twr_cln.models import User
from api_twr_cln.app import app
from api_twr_cln.handlers import get_user_by_api_key, create_user_with_api_key


@pytest.mark.asyncio
async def test_root(async_client):
    response = await async_client.get("/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "FastAPI"}


@pytest.mark.asyncio
async def test_connect_db(async_db):
    result = await async_db.execute(text("SELECT 1"))
    assert result.scalar() == 1


@pytest.mark.asyncio
async def test_create_user(async_db):
    users_data = [
        {"username": "First user", "api_key": "test"},
        {"username": "Second user", "api_key": "test2"},
        {"username": "Third user", "api_key": "test3"},
    ]
    async with async_db as session:
        users = [User(username=user_data['username'], api_key=user_data['api_key'], created_at=datetime.utcnow())
                 for user_data in users_data]
        session.add_all(users)
        await session.commit()
        for user in users:
            await session.refresh(user)

        result = await session.execute(select(User).filter(User.api_key == "test"))
        user = result.scalars().first()
        assert user.api_key == "test"

        result = await session.execute(select(User).filter(User.api_key == "test2"))
        user = result.scalars().first()
        assert user.api_key == "test2"

        result = await session.execute(select(User).filter(User.api_key == "test3"))
        user = result.scalars().first()
        assert user.api_key == "test3"


# @pytest.mark.asyncio
# async def test_create_tweet(async_client):
#     payload = {"tweet_data": "qwe"}
#     response = await async_client.post("/api/tweets", headers={"api-key": "test"}, json=payload)
#     assert response.status_code == 201


@pytest.mark.asyncio
async def test_start_page(async_client):
    response = await async_client.get("/api/users/me", headers={"api-key": "test"})
    assert response.status_code == 200
