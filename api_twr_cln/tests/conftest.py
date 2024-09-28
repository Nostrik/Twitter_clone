import sys
import os
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.ext.asyncio import AsyncSession

from api_twr_cln.app import app, get_db, create_user
from api_twr_cln.models import Base

TEST_DATABASE_URL = 'postgresql+asyncpg://admin:admin@db:5432/twitter_clone_test_db'

engine_test_db = create_engine(TEST_DATABASE_URL)
TestSessionLocal = sessionmaker(
    engine_test_db, expire_on_commit=False, class_=AsyncSession
)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db()


@pytest.fixture(scope="module")
def db():
    Base.metadata.create_all(bind=engine_test_db)

    db = TestSessionLocal()
    yield db
    db.close()


def pytest_configure():
    # print("Current sys.path:")
    # print(sys.path)
    pass
