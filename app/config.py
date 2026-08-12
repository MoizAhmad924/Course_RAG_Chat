from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Centralized application configuration.
    Values are loaded from environment variables / .env file.
    """

    app_name: str = "RAG Chatbot"
    debug: bool = True

    # Supabase credentials
    supabase_url: str
    supabase_key: str

    class Config:
        env_file = Path(__file__).resolve().parent.parent / ".env"


settings = Settings()