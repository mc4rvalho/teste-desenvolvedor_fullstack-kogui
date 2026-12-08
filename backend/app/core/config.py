from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    database_url: str = "sqlite:///./app.db"
    jwt_secret_key: str = Field(min_length=32)
    access_token_expire_minutes: int = 60
    backoffice_name: str = "BackOffice"
    backoffice_email: str = "backoffice@example.com"
    backoffice_login: str = "admin"
    backoffice_password: str = Field(min_length=12)
    demo_writer_password: str = Field(min_length=12)
    postgres_db: str = "kogui_books"
    postgres_user: str = "kogui"
    postgres_password: str = Field(min_length=12)
    cors_origins: str = "http://localhost:4200,http://127.0.0.1:4200"
    media_directory: str = "media"

    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8")


settings = Settings()
