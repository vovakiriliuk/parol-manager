from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///app/database/app.db"
    secret_key: str
    encryption_key: str
    token_expire_hours: int = 12

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()