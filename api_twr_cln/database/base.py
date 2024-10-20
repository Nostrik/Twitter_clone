from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import declarative_base  # fix warning
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.orm import selectinload, joinedload
from sqlalchemy.future import select
from sqlalchemy import delete, desc

DATABASE_URL = 'postgresql+asyncpg://admin:admin@db:5432/twitter_clone_db'

engine = create_async_engine(DATABASE_URL)

Base = declarative_base()

async_session = sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)
