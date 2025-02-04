import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.sql import text
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from datetime import datetime

from api_twr_cln.models import Tweet, Subscription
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


# @pytest.mark.asyncio
# async def test_start_page(async_client, override_session):
#     response = await async_client.get("/api/users/me", headers={"api-key": "test"})
#     assert response.status_code == 200
#     assert response.json() == {
#         "result": True,
#         "user": {"id": 1, "name": "First user", "folowers": []},
#     }
#
#     response = await async_client.get("/api/users/me", headers={"api-key": "test2"})
#     assert response.status_code == 200
#     assert response.json() == {
#         "result": True,
#         "user": {"id": 2, "name": "Second user", "folowers": []},
#     }
#
#     response = await async_client.get("/api/users/me", headers={"api-key": "test3"})
#     assert response.status_code == 200
#     assert response.json() == {
#         "result": True,
#         "user": {"id": 3, "name": "Third user", "folowers": []},
#     }
#
#
# @pytest.mark.asyncio
# async def test_medias(async_client, override_session, tmp_path):
#     dummy_file = tmp_path / "testimage.png"
#     with open(dummy_file, "wb") as image:
#         image.write(b"test")
#     response = await async_client.post(
#         "/api/medias",
#         headers={"api-key": "test"},
#         files={"file": ("test_image.png", open(dummy_file, "rb"), "image/png")},
#     )
#     assert response.status_code == 200
#
#
# @pytest.mark.asyncio(loop_scope="function")
# async def test_create_tweet(async_client, override_session, async_db):
#     payload = {"tweet_data": "qwe", "tweet_media_ids": [1]}
#     response = await async_client.post(
#         "/api/tweets", headers={"api-key": "test"}, json=payload
#     )
#     assert response.status_code == 200
#     assert response.json() == {"result": True, "tweet_id": 1}
#     tweet_from_db = await async_db.execute(select(Tweet).filter(Tweet.id == 1))
#     tweet = tweet_from_db.scalars().first()
#     assert tweet is not None
#     assert tweet.text == "qwe"
#     assert tweet.id == 1
#
#
# @pytest.mark.asyncio(loop_scope="function")
# async def test_delete_tweet(async_client, override_session):
#     payload = {"tweet_data": "qwe", "tweet_media_ids": [1]}
#     response = await async_client.post(
#         "/api/tweets", headers={"api-key": "test"}, json=payload
#     )
#     payload = {"tweet_id": 1}
#     response = await async_client.delete(
#         f"/api/tweets/{payload['tweet_id']}", headers={"api-key": "test2"}
#     )
#     assert response.status_code == 403
#     response = await async_client.delete(
#         f"/api/tweets/{payload['tweet_id']}", headers={"api-key": "test"}
#     )
#     assert response.status_code == 200
#     assert response.json() == {"result": True}
#
#
# @pytest.mark.asyncio(loop_scope="function")
# async def test_like_tweet(async_client, override_session, async_db):
#     payload = {"tweet_data": "qwe", "tweet_media_ids": [1]}
#     await async_client.post("/api/tweets", headers={"api-key": "test"}, json=payload)
#     payload = {"tweet_id": 1}
#     response = await async_client.post(
#         f"/api/tweets/{payload['tweet_id']}/likes", headers={"api-key": "test"}
#     )
#     assert response.status_code == 200
#     like_from_db = await async_db.execute(
#         select(Tweet).options(selectinload(Tweet.likes)).filter(Tweet.id == 1)
#     )
#     tweet_with_likes_from_db = like_from_db.scalars().first()
#     assert tweet_with_likes_from_db.likes is not None
#
#
# @pytest.mark.asyncio(loop_scope="function")
# async def test_unlike_tweet(async_client, override_session, async_db):
#     payload = {"tweet_data": "qwe", "tweet_media_ids": [1]}
#     await async_client.post("/api/tweets", headers={"api-key": "test"}, json=payload)
#     payload = {"tweet_id": 1}
#     response = await async_client.post(
#         f"/api/tweets/{payload['tweet_id']}/likes", headers={"api-key": "test"}
#     )
#     assert response.status_code == 200
#     like_from_db = await async_db.execute(
#         select(Tweet).options(selectinload(Tweet.likes)).filter(Tweet.id == 1)
#     )
#     tweet_with_likes_from_db = like_from_db.scalars().first()
#     assert tweet_with_likes_from_db.likes is not None
#     payload = {"tweet_id": 1}
#     response = await async_client.delete(
#         f"/api/tweets/{payload['tweet_id']}/likes", headers={"api-key": "test"}
#     )
#     assert response.status_code == 200
#     assert response.json() == {"result": True}
#
#     like_from_db = await async_db.execute(
#         select(Tweet).options(selectinload(Tweet.likes)).filter(Tweet.id == 1)
#     )
#     tweet_with_likes_from_db = like_from_db.scalars().first()
#     assert tweet_with_likes_from_db.likes == []
#
#
# @pytest.mark.asyncio(loop_scope="function")
# async def test_follow_user(async_client, override_session, async_db):
#     payload = {"user_id": 2}
#     response = await async_client.post(
#         f"/api/users/{payload['user_id']}/follow", headers={"api-key": "test"}
#     )
#     assert response.status_code == 200
#     assert response.json() == {"result": True}
#     subs_from_db = await async_db.execute(
#         select(Subscription).filter_by(follower_id=1, followed_id=payload["user_id"])
#     )
#     result_subs = subs_from_db.scalars().first()
#     assert result_subs is not None
#
#
# @pytest.mark.asyncio(loop_scope="function")
# async def test_unfollow_user(async_client, override_session, async_db):
#     payload = {"user_id": 2}
#     response = await async_client.post(
#         f"/api/users/{payload['user_id']}/follow", headers={"api-key": "test"}
#     )
#     assert response.status_code == 200
#     subs_from_db = await async_db.execute(
#         select(Subscription).filter_by(follower_id=1, followed_id=payload["user_id"])
#     )
#     result_subs = subs_from_db.scalars().first()
#     assert result_subs is not None
#     response = await async_client.delete(
#         f"/api/users/{payload['user_id']}/follow", headers={"api-key": "test"}
#     )
#     assert response.status_code == 200
#     assert response.json() == {"result": True}
#     subs_from_db = await async_db.execute(
#         select(Subscription).filter_by(follower_id=1, followed_id=payload["user_id"])
#     )
#     result_subs = subs_from_db.scalars().first()
#     assert result_subs is None
#
#
# @pytest.mark.asyncio(loop_scope="function")
# async def test_get_tweets(async_client, override_session):
#     response = await async_client.get("/api/tweets", headers={"api-key": "test"})
#     assert response.status_code == 200
