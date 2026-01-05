from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings."""

    # LLM Configuration
    llm_api_base: str = "http://localhost:8080/v1"
    llm_api_key: str = "your-api-key"
    llm_model: str = "gpt-3.5-turbo"

    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True

    # Chroma Configuration
    chroma_persist_dir: str = "./data/chroma"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
