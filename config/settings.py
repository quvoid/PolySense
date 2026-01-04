from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    POLYMARKET_API_URL: str = "https://clob.polymarket.com"
    LOG_LEVEL: str = "INFO"
    ENV: str = "development"
    DISCORD_WEBHOOK_URL: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
