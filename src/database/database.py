import logging
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

from src.core.config import settings

logger = logging.getLogger(__name__)

try:
    engine = create_async_engine(settings.ASYNC_DATABASE_URL, echo=False)
except Exception as e:
    logger.error(f"Ошибка создания engine: {e}")
    raise

AsyncSessionLocal = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

Base = declarative_base()


@asynccontextmanager
async def get_session():
    """
    Асинхронный контекстный менеджер для работы с сессией БД.
    Обеспечивает откат транзакций при возникновении ошибок.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            # Обычно commit делают вне get_session, но если хочешь, можно раскомментировать:
            # await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Ошибка в транзакции БД: {e}", exc_info=True)
            raise
