import os
from pydantic import BaseSettings, PostgresDsn

class Settings(BaseSettings):
    DATABASE_URL: PostgresDsn = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://procesa:procesa123@db:5432/procesaarchivos"
    )
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/0")
    UPLOAD_DIR: str = "/app/uploads"

settings = Settings()