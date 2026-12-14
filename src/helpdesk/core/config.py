from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
LogFormat = Literal["console", "json"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Helpdesk API"
    debug: bool = False
    log_level: LogLevel = "INFO"
    log_format: LogFormat = "console"


@lru_cache
def get_settings() -> Settings:
    return Settings()
