from __future__ import annotations

import shutil

from imageio_ffmpeg import get_ffmpeg_exe


def ffmpeg_executable() -> str | None:
    system_binary = shutil.which("ffmpeg")
    if system_binary:
        return system_binary
    try:
        return get_ffmpeg_exe()
    except Exception:
        return None


def input_args(url: str) -> list[str]:
    if url.startswith("rtsp://"):
        return ["-rtsp_transport", "tcp", "-i", url]
    return ["-i", url]
