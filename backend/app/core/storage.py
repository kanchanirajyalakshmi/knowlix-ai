from pathlib import Path


# Backend root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Document storage directory
STORAGE_DIR = BASE_DIR / "storage" / "uploads"

# Create directory if it doesn't exist
STORAGE_DIR.mkdir(parents=True, exist_ok=True)
