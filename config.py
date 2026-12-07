
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env", override=True)

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

CHROMA_DB_PATH = BASE_DIR / "chroma_db"
DATA_DIR = BASE_DIR / "data"

DATABASE_URL = os.getenv(
    "DATABASE_URL", "sqlite:///./finora.db"
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))
TOP_K = int(os.getenv("TOP_K", "5"))

if not GOOGLE_API_KEY:
    raise ValueError("Gemini API key is missing.")


