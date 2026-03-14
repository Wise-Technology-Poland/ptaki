from __future__ import annotations

import asyncio
import contextlib
import wave
from datetime import datetime
from pathlib import Path

import numpy as np

from ..config import ARCHIVE_DIR, LIVE_DIR
from ..db import add_archive_item
from .audio_enhancer import enhance_audio
from .bird_detector import detect_bird_activity
from .bird_identifier import BirdIdentifier
from .ffmpeg import ffmpeg_executable, input_args
from .state import AppState


class AudioPipeline:
    def __init__(self, state: AppState) -> None:
        self.state = state
        self.identifier = BirdIdentifier()
        self.audio_task: asyncio.Task | None = None
        self.hls_task: asyncio.Task | None = None
        self.stop_event = asyncio.Event()
        self.last_clip_started_at: datetime | None = None

    async def start(self) -> None:
        await self.stop()
        self.stop_event = asyncio.Event()
        ffmpeg_bin = ffmpeg_executable()
        self.state.ffmpeg_available = ffmpeg_bin is not None
        self.state.identifier_ready = False
        if not ffmpeg_bin or not self.state.config.camera_url:
            self.state.running = False
            return
        await self.identifier.ensure_loaded()
        self.state.identifier_ready = True
        self.state.running = True
        self.audio_task = asyncio.create_task(self._run_audio_capture())
        self.hls_task = asyncio.create_task(self._run_hls_preview())

    async def stop(self) -> None:
        self.stop_event.set()
        tasks = [task for task in [self.audio_task, self.hls_task] if task]
        for task in tasks:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
        self.audio_task = None
        self.hls_task = None
        self.state.running = False
        self.state.camera_connected = False

    async def _run_hls_preview(self) -> None:
        for file in LIVE_DIR.glob("*"):
            if file.is_file():
                file.unlink()

        preview_input = self.state.config.camera_url
        ffmpeg_bin = ffmpeg_executable()
        if not ffmpeg_bin:
            return
        command = [
            ffmpeg_bin,
            "-y",
            *input_args(preview_input),
            "-an",
            "-vf",
            "scale=960:-2",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-f",
            "hls",
            "-hls_time",
            "2",
            "-hls_list_size",
            "4",
            "-hls_flags",
            "delete_segments+append_list",
            str(LIVE_DIR / "stream.m3u8"),
        ]
        process = await asyncio.create_subprocess_exec(
            *command,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        try:
            await process.wait()
        except asyncio.CancelledError:
            process.kill()
            raise

    async def _run_audio_capture(self) -> None:
        cfg = self.state.config
        bytes_per_chunk = int(cfg.sample_rate * cfg.chunk_seconds * 2)
        ffmpeg_bin = ffmpeg_executable()
        if not ffmpeg_bin:
            self.state.camera_connected = False
            return
        command = [
            ffmpeg_bin,
            *input_args(cfg.camera_url),
            "-vn",
            "-ac",
            "1",
            "-ar",
            str(cfg.sample_rate),
            "-f",
            "s16le",
            "pipe:1",
        ]
        process = await asyncio.create_subprocess_exec(
            *command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        self.state.audio_format = f"PCM s16le / {cfg.sample_rate} Hz / mono"
        self.state.camera_connected = True
        stderr_task = asyncio.create_task(self._watch_stderr(process))
        try:
            while not self.stop_event.is_set():
                chunk = await process.stdout.readexactly(bytes_per_chunk)
                audio = np.frombuffer(chunk, dtype=np.int16).astype(np.float32) / 32768.0
                detected, rms = detect_bird_activity(audio, cfg.sample_rate, cfg.detection_threshold)
                if detected:
                    await self._store_detection(audio, rms)
        except asyncio.IncompleteReadError:
            self.state.camera_connected = False
        except asyncio.CancelledError:
            process.kill()
            raise
        finally:
            stderr_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await stderr_task
            if process.returncode is None:
                process.kill()
                await process.wait()
            self.state.camera_connected = False

    async def _watch_stderr(self, process: asyncio.subprocess.Process) -> None:
        while True:
            line = await process.stderr.readline()
            if not line:
                return
            text = line.decode(errors="ignore").strip().lower()
            if "audio:" in text:
                self.state.camera_connected = True

    async def _store_detection(self, audio: np.ndarray, rms: float) -> None:
        now = datetime.utcnow()
        if self.last_clip_started_at and (now - self.last_clip_started_at).total_seconds() < 3:
            return
        self.last_clip_started_at = now
        cfg = self.state.config
        enhanced = enhance_audio(audio, cfg.sample_rate, cfg.gain_db)
        file_name = now.strftime("%Y%m%d_%H%M%S_%f") + ".wav"
        clip_path = ARCHIVE_DIR / file_name
        self._write_wav(clip_path, enhanced, cfg.sample_rate)
        try:
            prediction = await self.identifier.identify(clip_path)
        except Exception:
            prediction = None
        if prediction is None or not prediction.is_bird:
            clip_path.unlink(missing_ok=True)
            return
        add_archive_item(prediction.species, prediction.confidence, clip_path, rms)
        self.state.last_detection_at = now
        self.state.last_species = prediction.species

    def _write_wav(self, path: Path, audio: np.ndarray, sample_rate: int) -> None:
        pcm = np.clip(audio, -1.0, 1.0)
        pcm = (pcm * 32767).astype(np.int16)
        with wave.open(str(path), "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(sample_rate)
            handle.writeframes(pcm.tobytes())
