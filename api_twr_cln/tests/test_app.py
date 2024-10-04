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
from api_twr_cln.app import get_db_as, create_user
from api_twr_cln.handlers import users_data

logger.remove()
logger.add(sys.stderr, level="DEBUG", format="<green>{level}</green>:     <magenta>"
                                             "[ {function} ]</magenta> <yellow>{message}</yellow>", colorize=True)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.append(project_root)
    # logger.info(sys.path)


# @pytest.mark.anyio
# async def test_root_work_ex():
#     async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
#         response = await ac.get("/")
#         assert response.status_code == 200


@pytest.mark.asyncio
async def test_setup_db(setup_test_db):
    assert True  # просто проверка, что тест запускается


@pytest.mark.asyncio
async def test_root(client2: AsyncClient):
    response = await client2.get("/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "FastAPI"}


@pytest.mark.asyncio
async def test_create_users():
    async with get_db_as() as session:
        await create_user(session, users_data)
    assert True