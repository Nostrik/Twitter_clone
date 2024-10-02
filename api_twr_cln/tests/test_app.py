import os
import sys
import datetime
import pytest
from httpx import ASGITransport, AsyncClient
from api_twr_cln.app import app
from loguru import logger

# import logging
# logging.basicConfig()
# logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

from api_twr_cln.models import User

logger.remove()
logger.add(sys.stderr, level="DEBUG", format="<green>{level}</green>:     <magenta>"
                                             "[ {function} ]</magenta> <yellow>{message}</yellow>", colorize=True)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.append(project_root)
    logger.info(sys.path)


# @pytest.mark.anyio
# async def test_root():
#     async with AsyncClient(
#         transport=ASGITransport(app=app), base_url="http://test"
#     ) as ac:
#         response = await ac.get("/")
#     assert response.status_code == 200
#     assert response.json() == {"Hello": "FastAPI"}


# @pytest.mark.asyncio
# async def test_root():
#     response = await client.get("/")
#     assert response.status_code == 200


@pytest.mark.asyncio
async def test_client_setup(client):
    assert client is not None
    logger.debug("Тест клиента выполнен успешно.")


@pytest.mark.asyncio
async def test_root(client):
    response = await client.get("/")
    assert response.status_code == 200
