import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    reports_dir: str = "reports"
    redis_url: str = "redis://redis:6379/0"

    UPLOAD_DIR: str = "temp_uploads"
    REDIS_DIR: str = "redis://redis:6379/0"


    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)