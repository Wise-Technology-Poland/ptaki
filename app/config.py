from __future__ import annotations

from pathlib import Path
from pydantic import BaseModel, Field


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
ARCHIVE_DIR = DATA_DIR / "archive"
LIVE_DIR = DATA_DIR / "live"
DB_PATH = DATA_DIR / "bird_monitor.db"
SETTINGS_PATH = DATA_DIR / "settings.json"


class CameraConfig(BaseModel):
    camera_url: str = ""
    detection_threshold: float = Field(default=0.012, ge=0.001, le=1.0)
    chunk_seconds: float = Field(default=3.0, ge=0.5, le=10.0)
    sample_rate: int = Field(default=48000, ge=8000, le=48000)
    gain_db: float = Field(default=10.0, ge=0.0, le=30.0)


def ensure_directories() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    LIVE_DIR.mkdir(parents=True, exist_ok=True)
