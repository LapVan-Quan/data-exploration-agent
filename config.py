from dotenv import load_dotenv
from pathlib import Path
import os

load_dotenv()

ROOT = Path(__file__).parent

CSV_DIR: str = ROOT / "data"

JSON_SCHEMA_PATH: str = ROOT / "schema.json"

# Database settings
DB_DIR = "db"
CHROMA_DB_PATH: str = ROOT / DB_DIR / "chroma_db"
CHROMA_COLLECTION_NAME: str = "datamodels"
SQLITE_DB_PATH: str = ROOT / DB_DIR / "database.db"
SQLITE_DB_URL:str = f"sqlite:///{SQLITE_DB_PATH}"

# Retrieval settings
SEARCH_K: int = 5
BM25_SEARCH_K: int = 5
HYBRID_RETRIEVER_WEIGHTS: list = [0.4, 0.6]

# Logging settings
LOG_LEVEL: str = "INFO"

MAX_RETRY: int = 2

CEREBRAS_API_KEY: str = os.getenv("CEREBRAS_API_KEY") 
API_URL: str  = "https://api.cerebras.ai/v1"
