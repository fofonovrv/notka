import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field
from logging.config import dictConfig
import logging
import sys
from datetime import timedelta
from aiogram.fsm.storage.base import DefaultKeyBuilder
from aiogram.fsm.storage.redis import RedisStorage

LOGS_DIR = Path("logs")
LOGS_FILE = LOGS_DIR / "bot.log"
LOGS_DIR.mkdir(parents=True, exist_ok=True)
if not LOGS_FILE.exists():
    LOGS_FILE.touch()

class Settings(BaseSettings):
    bot_token: str
    admin_ids: list[int] = []
    logging_backup_count: int = 10
    logging_max_bytes: int = 5242880
    logging_level: str = "INFO"
    backend_url: str = "http://backend:8000"
    backend_token: str = "backend_token"
    backend_timeout: int = 5
    rabbitmq_user: str = Field(alias="RABBITMQ_DEFAULT_USER")
    rabbitmq_pass: str = Field(alias="RABBITMQ_DEFAULT_PASS")
    rabbitmq_host: str = Field("rabbitmq", alias="RABBITMQ_HOST")
    rabbitmq_port: str = Field("5672", alias="RABBITMQ_PORT")
    redis_url: str = "redis://redis:6379/1"
    author_id: str = ""

    class Config:
        env_file = ".env"

settings = None

try:
    settings = Settings()
    storage = RedisStorage.from_url(
        url=settings.redis_url,
        key_builder=DefaultKeyBuilder(with_destiny=True),
        state_ttl=timedelta(days=30)
    )
except Exception as e:
    logging.basicConfig(level=logging.INFO)
    logging.error("Ошибка инициализации Settings: %s", e, exc_info=True)
    sys.exit(1)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'console': {
            'format': '%(asctime)s %(name)-12s %(levelname)-8s %(message)s',
        },
        'file': {
            'format': '%(asctime)s %(name)-12s %(levelname)-8s %(message)s'
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'console'
        },
        'file': {
            'level': settings.logging_level,
            'class': 'logging.handlers.RotatingFileHandler',
            'formatter': 'file',
            'filename': str(LOGS_FILE),  # Используем переменную пути
            'backupCount': settings.logging_backup_count,
            'maxBytes': settings.logging_max_bytes,
        }
    },
    'loggers': {
        '': {
            'level': settings.logging_level,
            'handlers': ['console', 'file'],
        },
        'aiormq.connection': {
            'level': 'INFO',
            'handlers': ['console'],
            'propagate': False,
        },
    }
}
dictConfig(LOGGING)