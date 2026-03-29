from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv
import os
# Load environment variables from .env file
load_dotenv()

# Define the application settings using Pydantic-BaseSettings
class Settings(BaseSettings):
    """Application settings."""

    # Define the application name, debug mode, database URL, and allowed origins for CORS. These values can be set in the .env file or will default to the specified values if not provided.
    APP_NAME: str = "RootNotes API"
    DEBUG: bool = os.getenv("DEBUG", "True") == "True"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./notes.db")
    ALLOWED_ORIGINS: list[str] = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    # Configure Pydantic to load environment variables from the .env file with UTF-8 encoding
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

@lru_cache()
def getAppConfig() -> Settings:
    """Get the application configuration."""
    return Settings()