from __future__ import annotations

import asyncio
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .config import BASE_DIR, CameraConfig, DATA_DIR, LIVE_DIR, RESOURCE_DIR, ensure_directories
from .db import init_db, list_archive
from .schemas import SettingsPayload, StatusPayload
from .services.pipeline import AudioPipeline
from .services.settings_service import load_settings, save_settings, set_state_config
from .services.state import AppState


if sys.platform.startswith("win"):
    # Proactor on Windows tends to raise noisy connection-reset traces with Uvicorn
    # when the browser closes HLS/static file requests mid-stream.
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


ensure_directories()
state = AppState()
pipeline = AudioPipeline(state)


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_directories()
    init_db()
    config = load_settings()
    set_state_config(state, config)
    if config.camera_url:
        await pipeline.start()
    yield
    await pipeline.stop()


app = FastAPI(title="Bird Monitor", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=RESOURCE_DIR / "app" / "static"), name="static")
app.mount("/data", StaticFiles(directory=DATA_DIR), name="data")
templates = Jinja2Templates(directory=str(RESOURCE_DIR / "app" / "templates"))


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
        },
    )


@app.get("/api/settings")
async def get_settings() -> CameraConfig:
    return state.config


@app.post("/api/settings")
async def update_settings(payload: SettingsPayload) -> dict:
    config = CameraConfig(**payload.model_dump())
    save_settings(config)
    set_state_config(state, config)
    await pipeline.start()
    return {"ok": True}


@app.get("/api/status")
async def get_status() -> StatusPayload:
    return StatusPayload(
        running=state.running,
        ffmpeg_available=state.ffmpeg_available,
        camera_connected=state.camera_connected,
        audio_format=state.audio_format,
        identifier_ready=state.identifier_ready,
        last_detection_at=state.last_detection_at,
        last_species=state.last_species,
    )


@app.get("/api/archive")
async def get_archive() -> list[dict]:
    return list_archive()


@app.get("/api/live")
async def get_live_manifest() -> dict:
    manifest = LIVE_DIR / "stream.m3u8"
    if not manifest.exists():
        return {"available": False, "url": None}
    version = int(manifest.stat().st_mtime)
    return {"available": True, "url": f"/data/live/stream.m3u8?v={version}"}


@app.get("/api/archive/audio/{item_id}")
async def get_archive_audio(item_id: int) -> FileResponse:
    rows = list_archive(limit=500)
    for row in rows:
        if row["id"] == item_id:
            path = Path(row["audio_path"])
            if path.exists():
                return FileResponse(path, media_type="audio/wav", filename=path.name)
            break
    raise HTTPException(status_code=404, detail="Nagranie nie istnieje")
