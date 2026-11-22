import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
ENV_PATH = PROJECT_ROOT / ".env"

if ENV_PATH.exists():
    load_dotenv(ENV_PATH)

API_ID = int(os.getenv("TELEGRAM_API_ID", "0"))
API_HASH = os.getenv("TELEGRAM_API_HASH", "REDACTED_TELEGRAM_API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Gemini API Keys rotation
gemini_keys_raw = os.getenv("GEMINI_API_KEY", "")
GEMINI_KEYS = [k.strip() for k in gemini_keys_raw.split(",") if k.strip()]

GEMINI_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-flash-latest",
    "gemini-3.8-flash"
]

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
MEDIA_CACHE_DIR = DATA_DIR / "media_cache"
MEDIA_CACHE_DIR.mkdir(parents=True, exist_ok=True)
SESSION_FILE = str(DATA_DIR / "kiberiz_client_session")

SERVER_HOST = os.getenv("CLIENT_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("PORT", os.getenv("CLIENT_PORT", "8088")))
