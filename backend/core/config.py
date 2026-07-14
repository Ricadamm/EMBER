from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "EMBER"
    DEBUG: bool = False
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "https://ember-app.vercel.app"]

    # HuggingFace
    HF_API_TOKEN: str = ""
    HF_PHISHING_MODEL: str = "distilbert-base-uncased-finetuned-sst-2-english"
    HF_EMOTION_MODEL: str = "j-hartmann/emotion-english-distilroberta-base"

    # Supabase
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
