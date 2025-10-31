from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from app.config import settings


# SQLAlchemy 2.0 Base
class Base(DeclarativeBase):
    pass


# Async engine
engine = create_async_engine(
    settings.database_url,
    echo=True,  # SQL ü¬ \E ( )
    future=True
)

# Async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)


# Dependency
async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session


# pt0 t¤ 0T
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
