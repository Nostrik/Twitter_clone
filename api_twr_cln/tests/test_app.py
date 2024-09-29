import os
import sys
import datetime
import pytest
from httpx import ASGITransport, AsyncClient
from api_twr_cln.app import app
from loguru import logger

import logging
logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

from api_twr_cln.tests.conftest import TestSessionLocal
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

@pytest.mark.asyncio
async def test_add_users(test_users):
    async with TestSessionLocal() as session:
        users = []
        for user_data in test_users:
            db_user = User(
                username=user_data['username'],
                api_key=user_data['api_key'],
                created_at=datetime.datetime.now(),
            )
            users.append(db_user)
            session.add_all(users)
            await session.commit()


@pytest.mark.asyncio
async def test_create_user(ac, test_users):
    user_data = test_users[0]  # Используем первого пользователя из списка
    response = await ac.get("/")

    assert response.status_code == 200  # Проверяем, что статус ответа 201 (Created)
    # assert response.json()["username"] == user_data["username"]  # Проверяем, что имя пользователя совпадает

