import pytest
from httpx import AsyncClient, ASGITransport

from api_twr_cln.app import app


@pytest.mark.asyncio
async def test_root(async_client):
    response = await async_client.get("/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "FastAPI"}
