import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "your_key_here")
    QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
    SQLITE_PATH = os.getenv("SQLITE_PATH", "./data/gtm_rag.db")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    SIGNAL_REFRESH_HOURS = int(os.getenv("SIGNAL_REFRESH_HOURS", "6"))
    MAX_PROSPECTS_PER_BULK = int(os.getenv("MAX_PROSPECTS_PER_BULK", "500"))
    REVIEW_MODE = os.getenv("REVIEW_MODE", "true").lower() == "true"
    CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.8"))

settings = Settings()
