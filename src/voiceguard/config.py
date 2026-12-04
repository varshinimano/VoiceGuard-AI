import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("VOICEGUARD_DATA_DIR", ROOT / "data"))
DB_PATH = Path(os.getenv("VOICEGUARD_DB_PATH", DATA_DIR / "voiceguard.db"))
MAX_BATCH_SIZE = int(os.getenv("VOICEGUARD_MAX_BATCH_SIZE", "1000"))
