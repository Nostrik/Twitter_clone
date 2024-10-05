import pytest
from httpx import AsyncClient, ASGITransport

from api_twr_cln.app import app


@pytest.mark.anyio
async def test_root_work_ex():  # PASSED
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/")
        assert response.status_code == 200
        assert response.json() == {"Hello": "FastAPI"}


@pytest.mark.asyncio
async def test_root(client: AsyncClient):  # FAILED
    response = await client.get("/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "FastAPI"}
