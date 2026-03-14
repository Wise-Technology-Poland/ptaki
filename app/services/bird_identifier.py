from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import birdnet


@dataclass
class BirdPrediction:
    species: str
    confidence: float
    is_bird: bool


class BirdIdentifier:
    def __init__(self) -> None:
        self._model = None
        self._lock = asyncio.Lock()

    async def ensure_loaded(self) -> None:
        if self._model is not None:
            return
        async with self._lock:
            if self._model is None:
                self._model = await asyncio.to_thread(
                    birdnet.load,
                    "acoustic",
                    "2.4",
                    "tf",
                )

    async def identify(self, audio_path: Path) -> BirdPrediction:
        await self.ensure_loaded()
        frame = await asyncio.to_thread(self._predict_dataframe, audio_path)
        if frame.empty:
            return BirdPrediction(
                species="Brak pewnego rozpoznania",
                confidence=0.0,
                is_bird=False,
            )

        top = frame.sort_values("confidence", ascending=False).iloc[0]
        label = str(top["species_name"])
        confidence = float(top["confidence"])
        is_bird = self._is_bird_label(label) and confidence >= 0.20
        if not is_bird:
            return BirdPrediction(
                species="Brak pewnego rozpoznania",
                confidence=confidence,
                is_bird=False,
            )
        return BirdPrediction(
            species=self._normalize_label(label),
            confidence=confidence,
            is_bird=True,
        )

    def _predict_dataframe(self, audio_path: Path):
        result = self._model.predict(
            str(audio_path),
            top_k=3,
            default_confidence_threshold=0.0,
            n_workers=1,
            n_producers=1,
            batch_size=1,
            overlap_duration_s=0.0,
            device="CPU",
            show_stats=None,
        )
        return result.to_dataframe()

    def _is_bird_label(self, label: str) -> bool:
        if "_" not in label:
            return False
        scientific, common = label.split("_", 1)
        return scientific.strip().lower() != common.strip().lower()

    def _normalize_label(self, label: str) -> str:
        if "_" not in label:
            return label
        scientific, common = label.split("_", 1)
        return f"{common} ({scientific})"
