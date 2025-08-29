# app/config.py
# -----------------------------
# Loads configuration values from environment variables,
# exposes them via a typed Settings object.
# This keeps secrets and environment-specific values out of code.
from dotenv import load_dotenv
load_dotenv(dotenv_path=".env.izgara") 
from pydantic import BaseModel
import os


class Settings(BaseModel):
    # Generic app info
    app_env: str = os.getenv("APP_ENV", "dev")            # dev / staging / prod
    host: str = os.getenv("APP_HOST", "127.0.0.1")        # where FastAPI binds
    port: int = int(os.getenv("APP_PORT", 8000))          # port for FastAPI

    # Twilio (for voice webhooks; used later)
    twilio_sid: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    twilio_token: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    twilio_number: str = os.getenv("TWILIO_PHONE_NUMBER", "")

    # OpenAI (Whisper STT + Chat LLM)
    openai_key: str = os.getenv("OPENAI_API_KEY", "")
    whisper_model: str = os.getenv("OPENAI_WHISPER_MODEL", "whisper-1")
    chat_model: str = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")

    # ElevenLabs (TTS). If you don’t have yet, leave blank and we’ll fallback later.
    el_key: str = os.getenv("ELEVENLABS_API_KEY", "")
    el_voice: str = os.getenv("ELEVENLABS_VOICE_ID", "")

    # Database (Postgres via SQLAlchemy)
    db_url: str = os.getenv("DATABASE_URL", "sqlite:///./local.db")  # fallback to local sqlite for unit tests

    # Redis (optional, for sessions/caching later)
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # n8n (notifications)
    n8n_booking_webhook: str = os.getenv("N8N_WEBHOOK_URL", "")

    # Restaurant info (used in replies/FAQ)
    tz: str = os.getenv("DEFAULT_TIMEZONE", "Europe/London")
    restaurant_name: str = os.getenv("RESTAURANT_NAME", "Izgara Restaurant")
    restaurant_phone: str = os.getenv("RESTAURANT_PHONE", "")
    restaurant_address: str = os.getenv("RESTAURANT_ADDRESS", "")
    opening_hours: str = os.getenv("RESTAURANT_OPENING_HOURS", "Mon–Sun 11:30–23:00")

# Create a singleton settings instance we import elsewhere
settings = Settings()

# TO RUN LOCALLY:
# python -c "from app.config import settings; print(settings.dict())"