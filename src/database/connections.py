import os

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.config import settings

bot_engine = create_async_engine(
    settings.BOT_DATABASE_URL, echo=False, pool_pre_ping=True
)

quran_engine = create_async_engine(
    settings.QURAN_DATABASE_URL,
    echo=False,
)

AsyncBotSession = async_sessionmaker(
    bind=bot_engine, class_=AsyncSession, expire_on_commit=False
)

AsyncQuranSession = async_sessionmaker(
    bind=quran_engine, class_=AsyncSession, expire_on_commit=False
)


class DatabaseProvider:
    @staticmethod
    def get_bot_session() -> AsyncSession:
        return AsyncBotSession()

    @staticmethod
    def get_quran_session() -> AsyncSession:
        return AsyncQuranSession()
