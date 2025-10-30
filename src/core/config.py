from pathlib import Path

from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding='utf-8',
        extra='allow'
    )

    # Настройки Telegram
    BOT_TOKEN: str

    # Настройки Redis
    REDIS_HOST: str
    REDIS_PORT: int

    # Настройки RabbitMQ
    RABBITMQ_USER: str
    RABBITMQ_PASSWORD: str
    RABBITMQ_HOST: str
    RABBITMQ_PORT: str
    QUEUE_NAME: str

    # Настройки базы данных
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    POSTGRES_HOST: str
    POSTGRES_PORT: str

    # Пути к папкам
    PICTURES_DIR: str
    FROM_USER_DIR: str
    PROCESSED_DIR: str
    FONT_DIR: str
    SYSTEM_IMAGES_DIR: str

    # Загрузка стандартного шрифта
    DEFAULT_FONT: str

    @property
    def MAIN_DIR(self) -> Path:
        return Path(__file__).resolve().parents[1]

    @property
    def PICTURES_PATH(self) -> Path:
        return self.MAIN_DIR / self.PICTURES_DIR

    @property
    def FROM_USER_PATH(self) -> Path:
        return self.PICTURES_PATH / self.FROM_USER_DIR

    @property
    def SYSTEM_IMAGES_PATH(self) -> Path:
        return self.PICTURES_PATH / self.SYSTEM_IMAGES_DIR

    @property
    def FONTS_PATH(self) -> Path:
        return self.MAIN_DIR / self.FONT_DIR

    @property
    def PROCESSED_PATH(self) -> Path:
        return self.PICTURES_PATH / self.PROCESSED_DIR

    @property
    def REDIS_URL(self):
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

    @property
    def ASYNC_DATABASE_URL(self):
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    @property
    def RABBITMQ_URL(self):
        return f"amqp://{self.RABBITMQ_USER}:{self.RABBITMQ_PASSWORD}@{self.RABBITMQ_HOST}:{self.RABBITMQ_PORT}/"


settings = Settings()
