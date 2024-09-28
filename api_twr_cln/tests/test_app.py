import os
import sys
import datetime
import pytest
from httpx import ASGITransport, AsyncClient
from api_twr_cln.app import app
from loguru import logger
from api_twr_cln.tests.conftest import TestSessionLocal
from api_twr_cln.models import User

logger.remove()
logger.add(sys.stderr, level="DEBUG", format="<green>{level}</green>:     <magenta>"
                                             "[ {function} ]</magenta> <yellow>{message}</yellow>", colorize=True)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.append(project_root)
    logger.info(sys.path)
    print(sys.path)


# @pytest.mark.anyio
# async def test_root():
#     async with AsyncClient(
#         transport=ASGITransport(app=app), base_url="http://test"
#     ) as ac:
#         response = await ac.get("/")
#     assert response.status_code == 200
#     assert response.json() == {"Hello": "FastAPI"}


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
