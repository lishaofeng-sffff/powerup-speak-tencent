"""Lightweight zero-dependency SQLite storage for China-native Tencent Cloud deployment.

Stores reading attempts (for scene leaderboards) and Friend PK challenges/entries
in data/powerup.db without requiring Google/Firebase.
"""

from __future__ import annotations

import json
import secrets
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "powerup.db"
_LOCK = threading.Lock()
_CONN: sqlite3.Connection | None = None


def _get_conn() -> sqlite3.Connection:
    global _CONN
    if _CONN is None:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS attempts (
                id TEXT PRIMARY KEY,
                player_name TEXT NOT NULL,
                scene_id TEXT NOT NULL,
                passage_id TEXT NOT NULL,
                passage_title TEXT NOT NULL,
                overall INTEGER NOT NULL,
                stars INTEGER NOT NULL,
                words INTEGER NOT NULL,
                pronunciation INTEGER NOT NULL,
                intonation INTEGER NOT NULL,
                spoken_text TEXT NOT NULL DEFAULT '',
                duration_sec REAL NOT NULL DEFAULT 0,
                created_at REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_attempts_scene_score
                ON attempts(scene_id, overall DESC, created_at DESC);

            CREATE TABLE IF NOT EXISTS pk_challenges (
                id TEXT PRIMARY KEY,
                creator_name TEXT NOT NULL,
                scene_id TEXT NOT NULL,
                passage_id TEXT NOT NULL,
                passage_title TEXT NOT NULL,
                sentences_json TEXT NOT NULL,
                overall INTEGER NOT NULL,
                stars INTEGER NOT NULL,
                words INTEGER NOT NULL,
                pronunciation INTEGER NOT NULL,
                intonation INTEGER NOT NULL,
                created_at REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS pk_entries (
                id TEXT PRIMARY KEY,
                challenge_id TEXT NOT NULL,
                player_name TEXT NOT NULL,
                overall INTEGER NOT NULL,
                stars INTEGER NOT NULL,
                words INTEGER NOT NULL,
                pronunciation INTEGER NOT NULL,
                intonation INTEGER NOT NULL,
                created_at REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_pk_entries_challenge
                ON pk_entries(challenge_id, overall DESC, created_at DESC);
            """
        )
        conn.commit()
        _CONN = conn
    return _CONN


def _clamp_int(val: Any, lo: int, hi: int, default: int = 0) -> int:
    try:
        return max(lo, min(hi, int(round(float(val)))))
    except Exception:
        return default


def save_attempt(payload: dict[str, Any]) -> dict[str, Any]:
    dims = payload.get("dimensions") or {}
    rec = {
        "id": secrets.token_hex(8),
        "playerName": str(payload.get("playerName") or "Doremi").strip()[:24] or "Doremi",
        "sceneId": str(payload.get("sceneId") or "travel").strip()[:32] or "travel",
        "passageId": str(payload.get("passageId") or "custom").strip()[:64] or "custom",
        "passageTitle": str(payload.get("passageTitle") or "Reading Practice").strip()[:120] or "Reading Practice",
        "overall": _clamp_int(payload.get("overall"), 0, 100, 0),
        "stars": _clamp_int(payload.get("stars"), 1, 5, 1),
        "words": _clamp_int(dims.get("words", payload.get("words")), 0, 100, 0),
        "pronunciation": _clamp_int(dims.get("pronunciation", payload.get("pronunciation")), 0, 100, 0),
        "intonation": _clamp_int(dims.get("duration", dims.get("intonation", payload.get("intonation"))), 0, 100, 0),
        "spokenText": str(payload.get("spokenText") or "")[:600],
        "durationSec": max(0.0, min(300.0, float(payload.get("durationSec") or 0.0))),
        "createdAt": time.time(),
    }
    with _LOCK:
        conn = _get_conn()
        conn.execute(
            """
            INSERT INTO attempts (
                id, player_name, scene_id, passage_id, passage_title,
                overall, stars, words, pronunciation, intonation,
                spoken_text, duration_sec, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rec["id"],
                rec["playerName"],
                rec["sceneId"],
                rec["passageId"],
                rec["passageTitle"],
                rec["overall"],
                rec["stars"],
                rec["words"],
                rec["pronunciation"],
                rec["intonation"],
                rec["spokenText"],
                rec["durationSec"],
                rec["createdAt"],
            ),
        )
        conn.commit()
    return rec


def list_attempts(scene_id: str | None = None, limit: int = 80) -> list[dict[str, Any]]:
    lim = max(1, min(200, int(limit)))
    with _LOCK:
        conn = _get_conn()
        if scene_id:
            rows = conn.execute(
                "SELECT * FROM attempts WHERE scene_id = ? ORDER BY overall DESC, created_at DESC LIMIT ?",
                (scene_id, lim),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM attempts ORDER BY created_at DESC LIMIT ?",
                (lim,),
            ).fetchall()
    return [
        {
            "id": r["id"],
            "playerName": r["player_name"],
            "sceneId": r["scene_id"],
            "passageId": r["passage_id"],
            "passageTitle": r["passage_title"],
            "overall": r["overall"],
            "stars": r["stars"],
            "words": r["words"],
            "pronunciation": r["pronunciation"],
            "intonation": r["intonation"],
            "spokenText": r["spoken_text"],
            "durationSec": r["duration_sec"],
            "createdAt": r["created_at"],
        }
        for r in rows
    ]


def create_pk_challenge(payload: dict[str, Any]) -> dict[str, Any]:
    dims = payload.get("dimensions") or {}
    raw_sentences = payload.get("sentences") or []
    sentences = [str(s).strip()[:260] for s in raw_sentences if str(s).strip()][:8]
    rec = {
        "id": secrets.token_urlsafe(6),
        "creatorName": str(payload.get("creatorName") or "Doremi").strip()[:24] or "Doremi",
        "sceneId": str(payload.get("sceneId") or "travel").strip()[:32] or "travel",
        "passageId": str(payload.get("passageId") or "custom").strip()[:64] or "custom",
        "passageTitle": str(payload.get("passageTitle") or "Reading Practice").strip()[:120] or "Reading Practice",
        "sentences": sentences,
        "overall": _clamp_int(payload.get("overall"), 0, 100, 0),
        "stars": _clamp_int(payload.get("stars"), 1, 5, 1),
        "words": _clamp_int(dims.get("words", payload.get("words")), 0, 100, 0),
        "pronunciation": _clamp_int(dims.get("pronunciation", payload.get("pronunciation")), 0, 100, 0),
        "intonation": _clamp_int(dims.get("duration", dims.get("intonation", payload.get("intonation"))), 0, 100, 0),
        "createdAt": time.time(),
    }
    with _LOCK:
        conn = _get_conn()
        conn.execute(
            """
            INSERT INTO pk_challenges (
                id, creator_name, scene_id, passage_id, passage_title,
                sentences_json, overall, stars, words, pronunciation, intonation, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rec["id"],
                rec["creatorName"],
                rec["sceneId"],
                rec["passageId"],
                rec["passageTitle"],
                json.dumps(rec["sentences"], ensure_ascii=False),
                rec["overall"],
                rec["stars"],
                rec["words"],
                rec["pronunciation"],
                rec["intonation"],
                rec["createdAt"],
            ),
        )
        conn.commit()
    return rec


def get_pk_challenge(challenge_id: str) -> dict[str, Any] | None:
    with _LOCK:
        conn = _get_conn()
        r = conn.execute("SELECT * FROM pk_challenges WHERE id = ?", (challenge_id,)).fetchone()
    if not r:
        return None
    try:
        sentences = json.loads(r["sentences_json"])
    except Exception:
        sentences = []
    return {
        "id": r["id"],
        "creatorName": r["creator_name"],
        "sceneId": r["scene_id"],
        "passageId": r["passage_id"],
        "passageTitle": r["passage_title"],
        "sentences": sentences,
        "overall": r["overall"],
        "stars": r["stars"],
        "words": r["words"],
        "pronunciation": r["pronunciation"],
        "intonation": r["intonation"],
        "createdAt": r["created_at"],
    }


def add_pk_entry(challenge_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    dims = payload.get("dimensions") or {}
    rec = {
        "id": secrets.token_hex(8),
        "challengeId": str(challenge_id)[:128],
        "playerName": str(payload.get("playerName") or "Doremi").strip()[:24] or "Doremi",
        "overall": _clamp_int(payload.get("overall"), 0, 100, 0),
        "stars": _clamp_int(payload.get("stars"), 1, 5, 1),
        "words": _clamp_int(dims.get("words", payload.get("words")), 0, 100, 0),
        "pronunciation": _clamp_int(dims.get("pronunciation", payload.get("pronunciation")), 0, 100, 0),
        "intonation": _clamp_int(dims.get("duration", dims.get("intonation", payload.get("intonation"))), 0, 100, 0),
        "createdAt": time.time(),
    }
    with _LOCK:
        conn = _get_conn()
        conn.execute(
            """
            INSERT INTO pk_entries (
                id, challenge_id, player_name, overall, stars,
                words, pronunciation, intonation, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rec["id"],
                rec["challengeId"],
                rec["playerName"],
                rec["overall"],
                rec["stars"],
                rec["words"],
                rec["pronunciation"],
                rec["intonation"],
                rec["createdAt"],
            ),
        )
        conn.commit()
    return rec


def list_pk_entries(challenge_id: str) -> list[dict[str, Any]]:
    with _LOCK:
        conn = _get_conn()
        rows = conn.execute(
            "SELECT * FROM pk_entries WHERE challenge_id = ? ORDER BY overall DESC, created_at DESC LIMIT 50",
            (challenge_id,),
        ).fetchall()
    return [
        {
            "id": r["id"],
            "challengeId": r["challenge_id"],
            "playerName": r["player_name"],
            "overall": r["overall"],
            "stars": r["stars"],
            "words": r["words"],
            "pronunciation": r["pronunciation"],
            "intonation": r["intonation"],
            "createdAt": r["created_at"],
        }
        for r in rows
    ]
