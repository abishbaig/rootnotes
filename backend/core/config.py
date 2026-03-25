from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os
# Load environment variables from .env file
load_dotenv()

# Define the application settings using Pydantic-BaseSettings
class Settings(BaseSettings):
    """Application settings."""

    APP_NAME: str = "RootNotes API"
    DEBUG: bool = os.getenv("DEBUG", "True") == "True"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./notes.db")
    

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }

settings = Settings()
