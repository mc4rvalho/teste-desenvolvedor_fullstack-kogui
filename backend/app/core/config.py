from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./app.db"
    jwt_secret_key: str = "local-development-secret-change-before-deploying"
    access_token_expire_minutes: int = 60
    backoffice_name: str = "BackOffice"
    backoffice_email: str = "backoffice@example.com"
    backoffice_login: str = "admin"
    backoffice_password: str = "change-me-before-deploying"
    media_directory: str = "media"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
