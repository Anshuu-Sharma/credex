from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    GEMINI_API_KEY: str = ""
    DATABASE_URL: str = "sqlite+aiosqlite:///./credex.db"
    UPLOAD_DIR: str = "./uploads"
    FRONTEND_URL: str = "http://localhost:3000"
    MODEL_CACHE_DIR: str = "./model_cache"
    REDIS_URL: str = "redis://localhost:6379/0"
    ANTHROPIC_API_KEY: str = ""

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
