from __future__ import annotations

import json

from .state import AppState
from ..config import CameraConfig, SETTINGS_PATH, ensure_directories


def load_settings() -> CameraConfig:
    ensure_directories()
    if not SETTINGS_PATH.exists():
        config = CameraConfig()
        save_settings(config)
        return config
    return CameraConfig.model_validate_json(SETTINGS_PATH.read_text(encoding="utf-8"))


def save_settings(config: CameraConfig) -> None:
    ensure_directories()
    SETTINGS_PATH.write_text(
        json.dumps(config.model_dump(), ensure_ascii=True, indent=2),
        encoding="utf-8",
    )


def set_state_config(state: AppState, config: CameraConfig) -> None:
    state.config = config
