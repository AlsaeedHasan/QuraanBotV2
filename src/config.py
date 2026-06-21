import logging
from logging.handlers import RotatingFileHandler
from typing import Any

import pytz
from pydantic_settings import BaseSettings, SettingsConfigDict

log_format = (
    "%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
)

file_handler = RotatingFileHandler(
    "bot.log", maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
)
file_handler.setFormatter(logging.Formatter(log_format))

console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter(log_format))

logging.basicConfig(level=logging.INFO, handlers=[file_handler, console_handler])

logger = logging.getLogger("QuraanBot")


class Settings(BaseSettings):
    API_ID: int
    API_HASH: str
    BOT_TOKEN: str
    OWNER_ID: int = 5451878368

    DB_USER: str = "postgres"
    DB_PASSWORD: str = "secret_password"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432

    DB_NAME: str = "quraan_bot_db"
    QURAN_DB_NAME: str = "quran.db"

    timezone_str: str = "Africa/Cairo"
    BOT_STATE: dict[str, Any] = {"maintenance": False}

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    @property
    def BOT_DATABASE_URL(self) -> str:
        logger.info(
            f"Connecting to PostgreSQL database at {self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def QURAN_DATABASE_URL(self) -> str:
        return f"sqlite+aiosqlite:///assets/{self.QURAN_DB_NAME}"

    @property
    def BOT_TIMEZONE(self):
        return pytz.timezone(self.timezone_str)


settings = Settings()
