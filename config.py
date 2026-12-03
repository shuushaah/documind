import os
from dotenv import load_dotenv

load_dotenv()

# Paths
DATA_DIR = "data"
CHROMA_DIR = "chroma_db"

# Models (from .env)
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")

# Retrieval settings
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
TOP_K = 4
MAX_REQUERY = 2