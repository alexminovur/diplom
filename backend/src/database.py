from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

# Локальная SQLite БД в файле
DATABASE_URL = "sqlite+aiosqlite:///./backend/test.db"


engine = create_async_engine(DATABASE_URL, echo=True)

new_async_session = async_sessionmaker(engine, expire_on_commit=False)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# Dependency для FastAPI
async def get_session():
    async with new_async_session() as session:
        yield session

class Base(DeclarativeBase):
    pass