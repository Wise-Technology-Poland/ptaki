from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field


class SettingsPayload(BaseModel):
    camera_url: str = Field(min_length=1)


class ArchiveItem(BaseModel):
    id: int
    detected_at: datetime
    species: str
    confidence: float
    audio_path: str
    rms: float


class StatusPayload(BaseModel):
    running: bool
    ffmpeg_available: bool
    camera_connected: bool
    audio_format: str
    identifier_ready: bool
    last_detection_at: datetime | None = None
    last_species: str | None = None
