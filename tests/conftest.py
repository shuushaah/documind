import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
# Dummy values so modules import without real credentials (CI).
os.environ.setdefault("GOOGLE_API_KEY", "test-key")
os.environ.setdefault("EMBEDDING_MODEL", "gemini-embedding-001")
