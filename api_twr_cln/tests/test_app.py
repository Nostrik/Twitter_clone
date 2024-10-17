import pytest
from httpx import AsyncClient, ASGITransport

from api_twr_cln.app import app

pytestmark = pytest.mark.asyncio


async def test_root_work_ex():  # PASSED
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/")
        assert response.status_code == 200
        assert response.json() == {"Hello": "FastAPI"}


#cef fdsl;kghpodstrfigjksldkNVl;asuerfhpoae rwisdfh
#     response = await async_client.get('/')
#     assert response.status_code == 200
#     assert response.json() == {"Hello": "FastAPI"}sdlk bunpoewjkf


async def test_root(client2):
    response = await client2.get('/')
    assert response.status_code == 200
    assert response.json() == {"Hello": "FastAPI"}


# async def test_add_users(get_test_db, create_user):
#     await create_user(get_test_db)
