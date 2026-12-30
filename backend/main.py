"""Stateless FastAPI backend for PowerUp Speak — British English Reading & PK Studio.

Features:
- 10 Cambridge Power Up Level 2-3 scenes with fresh story rotation
- Studio Eva (MiniMax Speech 2.8 HD disk-cached) + Edge Neural UK TTS playback
- 3-Dimension Scoring Engine (Words, Pronunciation, Intonation) with exact star thresholds
- Serves public Firebase Web SDK configuration for Firestore & Google Sign-In
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .asr_service import extract_server_acoustics, get_asr_status, transcribe_audio_file
from .curriculum import SCENE_MAP, get_passage, list_scenes_summary
from .scoring import evaluate_reading
from .tts_service import (
    DEFAULT_VOICE_PROFILE,
    get_available_engines,
    get_minimax_status,
    get_voice_profiles,
    synthesize_british_audio,
)

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
FIREBASE_CONFIG_PATH = BASE_DIR / "firebase-applet-config.json"
MAX_AUDIO_BYTES = 6 * 1024 * 1024  # 6 MB ceiling for kid reading clips

app = FastAPI(title="PowerUp Speak Studio", version="3.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EvaluateRequest(BaseModel):
    passage_id: str = ""
    scene_id: str = "travel"
    passage_title: str = "Reading Practice"
    player_name: str = "Doremi"
    target_text: str
    spoken_text: str = ""
    asr_available: bool = False
    asr_confidence: float = 0.0
    acoustics: dict[str, Any] = Field(default_factory=dict)


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "version": "3.0.0",
        "scenes": len(SCENE_MAP),
        "tts_engines": get_available_engines(),
        "minimax": get_minimax_status(),
        "voice_profiles": get_voice_profiles(),
        "asr": get_asr_status(),
    }


@app.get("/api/scenes")
def api_scenes() -> dict[str, Any]:
    return {
        "scenes": list_scenes_summary(),
        "engines": get_available_engines(),
        "minimax": get_minimax_status(),
        "voice_profiles": get_voice_profiles(),
        "asr": get_asr_status(),
    }


@app.get("/api/passage")
def api_passage(
    scene: str = Query(default="travel"),
    exclude: str = Query(default=""),
    passage_id: str = Query(default=""),
) -> dict[str, Any]:
    exclude_ids = [x.strip() for x in exclude.split(",") if x.strip()]
    return get_passage(scene_id=scene, exclude_ids=exclude_ids, passage_id=passage_id or None)


@app.get("/api/tts")
def api_tts(
    text: str = Query(..., min_length=1, max_length=600),
    speed: float = Query(default=1.0, ge=0.65, le=1.15),
    engine: str = Query(default="auto"),
    voice: str = Query(default=DEFAULT_VOICE_PROFILE),
) -> Response:
    result = synthesize_british_audio(
        text=text, speed=speed, preferred_engine=engine, voice_profile=voice
    )
    if result["status"] == "audio":
        native_speed = result.get("native_speed", speed)
        return Response(
            content=result["audio_bytes"],
            media_type=result["media_type"],
            headers={
                "X-TTS-Engine": result["engine_label"],
                "X-TTS-Native-Speed": f"{float(native_speed):.2f}",
                "Cache-Control": "public, max-age=86400",
            },
        )
    return JSONResponse(content=result, status_code=200)


@app.post("/api/evaluate")
def api_evaluate(req: EvaluateRequest) -> dict[str, Any]:
    result = evaluate_reading(req.model_dump())
    result["asr_engine"] = get_asr_status()["label"]
    return result


@app.post("/api/evaluate-audio")
async def api_evaluate_audio(
    audio: UploadFile = File(...),
    target_text: str = Form(...),
    scene_id: str = Form("travel"),
    passage_id: str = Form(""),
    passage_title: str = Form("Reading Practice"),
    player_name: str = Form("Doremi"),
    spoken_text: str = Form(""),
    asr_confidence: float = Form(0.0),
    acoustics_json: str = Form("{}"),
) -> dict[str, Any]:
    """Stateless audio scoring endpoint: analyzes uploaded reading audio and returns
    3-dimension scores without persisting local files or SQLite state.
    """
    raw_bytes = await audio.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Empty audio upload")
    if len(raw_bytes) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Audio clip exceeds 6MB limit")

    try:
        client_acoustics = json.loads(acoustics_json) if acoustics_json else {}
        if not isinstance(client_acoustics, dict):
            client_acoustics = {}
    except Exception:
        client_acoustics = {}

    suffix = ".webm"
    mime_type = (audio.content_type or "audio/webm").split(";")[0].strip().lower()
    if "wav" in mime_type:
        suffix = ".wav"
    elif "mp4" in mime_type or "m4a" in mime_type:
        suffix = ".m4a"
    elif "ogg" in mime_type:
        suffix = ".ogg"

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=True) as tmp:
        tmp.write(raw_bytes)
        tmp.flush()
        tmp_path = Path(tmp.name)

        asr_res = transcribe_audio_file(tmp_path, initial_prompt=target_text)
        final_spoken = asr_res["transcript"] or spoken_text.strip()
        final_conf = asr_res["confidence"] if asr_res["asr_used"] else float(asr_confidence or 0.0)

        merged_acoustics = dict(client_acoustics)
        if not merged_acoustics or float(merged_acoustics.get("avg_rms", 0)) <= 0:
            server_ac = extract_server_acoustics(tmp_path, target_text)
            for k, v in server_ac.items():
                merged_acoustics.setdefault(k, v)

    result = evaluate_reading(
        {
            "passage_id": passage_id,
            "target_text": target_text,
            "spoken_text": final_spoken,
            "asr_available": bool(asr_res["asr_used"] or spoken_text.strip()),
            "asr_confidence": final_conf,
            "acoustics": merged_acoustics,
        }
    )
    result["recognized_text"] = final_spoken
    result["asr_engine"] = asr_res["asr_engine"]
    result["asr_offline_used"] = asr_res["asr_used"]
    return result


@app.get("/firebase-applet-config.json")
def serve_firebase_config() -> FileResponse:
    if not FIREBASE_CONFIG_PATH.exists():
        raise HTTPException(status_code=404, detail="Firebase config not found")
    return FileResponse(
        FIREBASE_CONFIG_PATH,
        media_type="application/json",
        headers={"Cache-Control": "public, max-age=300"},
    )


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")
