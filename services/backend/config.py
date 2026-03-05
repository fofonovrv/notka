from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import List


class Settings(BaseSettings):
    DEBUG: bool = False
    SERVICE_ROLE: str = "backend"
    SECRET_KEY: str
    DATABASE_URL: str
    API_TOKENS: List[str] = []
    rabbitmq_user: str = Field("user", alias="RABBITMQ_DEFAULT_USER")
    rabbitmq_pass: str = Field("password", alias="RABBITMQ_DEFAULT_PASS")
    rabbitmq_host: str = Field("rabbitmq", alias="RABBITMQ_HOST")
    rabbitmq_port: str = Field("5672", alias="RABBITMQ_PORT")
    CSRF_TRUSTED_ORIGINS: List[str] = ["http://localhost", "http://127.0.0.1"]
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1"]
    LOGGING_LEVEL: str = "INFO"
    LOGGING_BACKUP_COUNT: int = 10
    LOGGING_MAX_BYTES: int = 5242880
    redis_url: str = "redis://redis:6379/2"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    bot_token: str = ""


settings = Settings()
