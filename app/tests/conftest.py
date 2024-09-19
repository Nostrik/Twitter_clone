import pytest
import sys
import os

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm.session import sessionmaker

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.app import app
from app.app import get_db

TEST_DATABASE_URL = 'postgresql+asyncpg://admin:admin@db:5432/twitter_clone_test_db'

engine_test_db = create_async_engine(TEST_DATABASE_URL)

test_async_session = sessionmaker(
    engine_test_db, expire_on_commit=False, class_=AsyncSession
)


async def get_test_db():
    db = test_async_session()
    try:
        yield db
    finally:
        db.close()
