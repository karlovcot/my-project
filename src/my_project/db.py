from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

engine = create_async_engine("sqlite+aiosqlite:///./database.db", echo=True)

session = async_sessionmaker(engine, expire_on_commit=False)


async def init_db():
    from my_project.models import Base
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)