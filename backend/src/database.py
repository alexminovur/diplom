from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
import os

DATABASE_URL = os.getenv('DATABASE_URL', "postgresql+asyncpg://postgres:password@localhost:5432/diplom")

engine = create_async_engine(DATABASE_URL, echo=True)
new_async_session = async_sessionmaker(engine, expire_on_commit=False)

class Model(DeclarativeBase):
    pass

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Model.metadata.create_all)

# Dependency для FastAPI
async def get_session():
    async with new_async_session() as session:
        yield session


async def delete_db():
    async with engine.begin() as conn:
        await conn.run_sync(Model.metadata.drop_all)
