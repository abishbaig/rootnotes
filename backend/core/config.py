from pydantic_settings import BaseSettings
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

    # Configure Pydantic to load environment variables from the .env file with UTF-8 encoding
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }

# Create an instance of the Settings class to access the application configuration throughout the codebase
settings = Settings()