import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
STORAGE_DIR = BASE_DIR / "storage"
DB_PATH = STORAGE_DIR / "kinetic_brain.db"
VECTOR_DB_PATH = STORAGE_DIR / "chroma_db"
LOG_DIR = BASE_DIR / "logs"

# Ensure storage directories exist
os.makedirs(STORAGE_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# Application Settings
OLLAMA_BASE_URL = "http://localhost:11434"
LOG_LEVEL = "DEBUG"

# Security Settings
AUTO_EXECUTE_SAFE_READS = True
AUTO_EXECUTE_SAFE_WRITES = False # Require confirmation by default
