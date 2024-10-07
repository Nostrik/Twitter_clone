import pytest
from httpx import AsyncClient, ASGITransport

from api_twr_cln.app import app

pytestmark = pytest.mark.asyncio


async def test_root_work_ex():  # PASSED
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/")
        assert response.status_code == 200
        assert response.json() == {"Hello": "FastAPI"}


async def test_root(async_client: AsyncClient):
    response = await async_client.get('/')
    assert response.status_code == 200
    assert response.json() == {"Hello": "FastAPI"}
