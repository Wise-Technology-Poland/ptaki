from __future__ import annotations

import numpy as np


def detect_bird_activity(audio: np.ndarray, sample_rate: int, threshold: float) -> tuple[bool, float]:
    if audio.size == 0:
        return False, 0.0

    rms = float(np.sqrt(np.mean(np.square(audio))))
    if rms < threshold:
        return False, rms

    spectrum = np.abs(np.fft.rfft(audio))
    freqs = np.fft.rfftfreq(audio.size, d=1.0 / sample_rate)
    band_mask = (freqs >= 1500) & (freqs <= 10000)
    band_energy = float(np.mean(spectrum[band_mask])) if np.any(band_mask) else 0.0
    total_energy = float(np.mean(spectrum)) if spectrum.size else 0.0
    is_bird_like = total_energy > 0.0 and (band_energy / total_energy) > 1.35
    return is_bird_like, rms
