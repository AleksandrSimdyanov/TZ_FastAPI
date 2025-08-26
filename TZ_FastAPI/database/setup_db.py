from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from database.models import Base

SQL_URL = "sqlite+aiosqlite:///restFastAPI_db.sqlite3"

engine = create_async_engine(url=SQL_URL)
async_session = async_sessionmaker(engine, expire_on_commit=False)

async def get_db():
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()

async def async_main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)