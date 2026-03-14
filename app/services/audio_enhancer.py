from __future__ import annotations

import numpy as np
from scipy.signal import butter, lfilter


def enhance_audio(audio: np.ndarray, sample_rate: int, gain_db: float) -> np.ndarray:
    if audio.size == 0:
        return audio
    filtered = _bandpass(audio, sample_rate)
    gain = 10 ** (gain_db / 20.0)
    amplified = filtered * gain
    peak = np.max(np.abs(amplified))
    if peak > 0.98:
        amplified = amplified / peak * 0.98
    return amplified.astype(np.float32)


def _bandpass(audio: np.ndarray, sample_rate: int) -> np.ndarray:
    low_hz = 1500.0
    high_hz = min(sample_rate / 2.0 - 200.0, 10000.0)
    if high_hz <= low_hz:
        return audio
    b, a = butter(4, [low_hz, high_hz], btype="bandpass", fs=sample_rate)
    return lfilter(b, a, audio)
