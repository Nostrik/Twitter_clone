from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm.session import sessionmaker

DATABASE_URL = 'postgresql+asyncpg://admin:admin@db:5432/twitter_clone_db'
# DATABASE_URL = 'postgresql+asyncpg://admin@db:5432/twitter_clone_db'
engine = create_async_engine(DATABASE_URL)

Base = declarative_base()

async_session = sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)

# session = async_session()
