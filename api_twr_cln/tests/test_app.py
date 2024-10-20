import pytest
from httpx import AsyncClient, ASGITransport

from api_twr_cln.app import app

pytestmark = pytest.mark.asyncio


@pytest.mark.asyncio
async def test_root_work_ex(create_user):  # PASSED
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/")
        assert create_user
        assert response.status_code == 200
        assert response.json() == {"Hello": "FastAPI"}


@pytest.mark.asyncio
async def test_root(client2):
    response = await client2.get('/')
    assert response.status_code == 200
    assert response.json() == {"Hello": "FastAPI"}

