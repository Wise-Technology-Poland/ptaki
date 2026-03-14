from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from ..config import CameraConfig


@dataclass
class AppState:
    config: CameraConfig = field(default_factory=CameraConfig)
    running: bool = False
    ffmpeg_available: bool = False
    camera_connected: bool = False
    identifier_ready: bool = False
    audio_format: str = "Nieznany"
    last_detection_at: datetime | None = None
    last_species: str | None = None
