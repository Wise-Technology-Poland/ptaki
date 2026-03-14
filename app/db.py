from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterator

from .config import DB_PATH, ensure_directories


def init_db() -> None:
    ensure_directories()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS archive (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                detected_at TEXT NOT NULL,
                species TEXT NOT NULL,
                confidence REAL NOT NULL,
                audio_path TEXT NOT NULL,
                rms REAL NOT NULL
            )
            """
        )
        conn.commit()


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    ensure_directories()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def add_archive_item(species: str, confidence: float, audio_path: Path, rms: float) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO archive (detected_at, species, confidence, audio_path, rms)
            VALUES (?, ?, ?, ?, ?)
            """,
            (datetime.utcnow().isoformat(), species, confidence, str(audio_path), rms),
        )
        conn.commit()


def list_archive(limit: int = 100) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT id, detected_at, species, confidence, audio_path, rms
            FROM archive
            ORDER BY detected_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]
