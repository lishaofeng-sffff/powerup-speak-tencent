"""Zero-dependency Python 3 stdlib HTTP server for PowerUp Speak on Cloud Run.

Serves:
- GET  /                             -> frontend/index.html
- GET  /static/*                     -> frontend static assets (JS/CSS/icons)
- GET  /firebase-applet-config.json  -> public Firebase Web SDK configuration
- GET  /api/health                   -> service health & voice profile status
- GET  /api/scenes                   -> 10 Power Up Level 2-3 scenes & voice list
- GET  /api/passage                  -> fresh passage rotation (Eva-cached first)
- GET  /api/tts                      -> cached MiniMax Eva 2.8 HD studio MP3 / fallback
- POST /api/evaluate                 -> stateless 3-dimension reading evaluation
- POST /api/evaluate-audio           -> stateless audio upload evaluation
"""

from __future__ import annotations

import json
import mimetypes
import os
import tempfile
from email.parser import BytesParser
from email.policy import default as email_default_policy
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

from backend.asr_service import extract_server_acoustics, get_asr_status, transcribe_audio_file
from backend.curriculum import SCENE_MAP, get_passage, list_scenes_summary
from backend.local_db import (
    add_pk_entry,
    create_pk_challenge,
    get_pk_challenge,
    list_attempts,
    list_pk_entries,
    save_attempt,
)
from backend.scoring import evaluate_reading
from backend.tts_service import (
    DEFAULT_VOICE_PROFILE,
    get_available_engines,
    get_minimax_status,
    get_voice_profiles,
    synthesize_british_audio,
)

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = (BASE_DIR / "frontend").resolve()
MAX_AUDIO_BYTES = 6 * 1024 * 1024  # 6 MB ceiling for reading clips
MAX_JSON_BYTES = 512 * 1024

EXTRA_MIME_TYPES = {
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".html": "text/html; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".ico": "image/x-icon",
}


def _guess_mime(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in EXTRA_MIME_TYPES:
        return EXTRA_MIME_TYPES[ext]
    guessed, _ = mimetypes.guess_type(str(path))
    return guessed or "application/octet-stream"


def _parse_multipart(content_type: str, body: bytes) -> tuple[dict[str, str], dict[str, tuple[bytes, str]]]:
    """Parse multipart/form-data using Python 3 stdlib email.parser (Python 3.13+ safe)."""
    header_bytes = f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8")
    msg = BytesParser(policy=email_default_policy).parsebytes(header_bytes + body)
    fields: dict[str, str] = {}
    files: dict[str, tuple[bytes, str]] = {}
    if not msg.is_multipart():
        return fields, files
    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        if not name:
            continue
        filename = part.get_filename()
        payload = part.get_payload(decode=True) or b""
        if filename is not None:
            files[name] = (payload, part.get_content_type() or "application/octet-stream")
        else:
            fields[name] = payload.decode("utf-8", errors="replace")
    return fields, files


class PowerUpHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        # Compact single-line request log suitable for Cloud Run stdout
        print(f"[http] {self.address_string()} - {format % args}", flush=True)

    def _send_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS, HEAD")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")

    def _send_bytes(
        self,
        body: bytes,
        content_type: str,
        status: int = 200,
        extra_headers: dict[str, str] | None = None,
        head_only: bool = False,
    ) -> None:
        self.send_response(status)
        self._send_cors_headers()
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        if not head_only and body:
            self.wfile.write(body)

    def _send_json(self, data: Any, status: int = 200, extra_headers: dict[str, str] | None = None) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self._send_bytes(raw, "application/json; charset=utf-8", status=status, extra_headers=extra_headers)

    def _send_file(self, path: Path, cache_control: str = "public, max-age=300", head_only: bool = False) -> None:
        if not path.exists() or not path.is_file():
            self._send_json({"detail": "Not found"}, status=HTTPStatus.NOT_FOUND)
            return
        data = path.read_bytes()
        self._send_bytes(
            data,
            _guess_mime(path),
            status=HTTPStatus.OK,
            extra_headers={"Cache-Control": cache_control},
            head_only=head_only,
        )

    def _read_body(self, max_bytes: int) -> bytes | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json({"detail": "Invalid Content-Length"}, status=HTTPStatus.BAD_REQUEST)
            return None
        if length < 0 or length > max_bytes:
            self._send_json({"detail": "Payload too large"}, status=HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
            return None
        return self.rfile.read(length) if length > 0 else b""

    def do_OPTIONS(self) -> None:
        self._send_bytes(b"", "text/plain", status=HTTPStatus.NO_CONTENT)

    def do_HEAD(self) -> None:
        self._handle_get(head_only=True)

    def do_GET(self) -> None:
        self._handle_get(head_only=False)

    def _handle_get(self, head_only: bool = False) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/" or path == "/index.html":
            self._send_file(FRONTEND_DIR / "index.html", cache_control="no-cache", head_only=head_only)
            return

        if path.startswith("/static/"):
            rel = unquote(path[len("/static/"):]).lstrip("/")
            try:
                target = (FRONTEND_DIR / rel).resolve()
                if not target.is_relative_to(FRONTEND_DIR):
                    self._send_json({"detail": "Forbidden"}, status=HTTPStatus.FORBIDDEN)
                    return
            except Exception:
                self._send_json({"detail": "Invalid path"}, status=HTTPStatus.BAD_REQUEST)
                return
            self._send_file(target, cache_control="public, max-age=3600", head_only=head_only)
            return

        if path == "/api/health":
            payload = {
                "status": "ok",
                "version": "3.1.0-cn",
                "scenes": len(SCENE_MAP),
                "tts_engines": get_available_engines(),
                "minimax": get_minimax_status(),
                "voice_profiles": get_voice_profiles(),
                "asr": get_asr_status(),
                "storage": "sqlite",
            }
            if head_only:
                self._send_bytes(b"", "application/json; charset=utf-8", status=HTTPStatus.OK, head_only=True)
            else:
                self._send_json(payload)
            return

        if path == "/api/scenes":
            self._send_json(
                {
                    "scenes": list_scenes_summary(),
                    "engines": get_available_engines(),
                    "minimax": get_minimax_status(),
                    "voice_profiles": get_voice_profiles(),
                    "asr": get_asr_status(),
                }
            )
            return

        if path == "/api/passage":
            scene = (qs.get("scene") or ["travel"])[0]
            exclude_raw = (qs.get("exclude") or [""])[0]
            passage_id = (qs.get("passage_id") or [""])[0]
            exclude_ids = [x.strip() for x in exclude_raw.split(",") if x.strip()]
            self._send_json(get_passage(scene_id=scene, exclude_ids=exclude_ids, passage_id=passage_id or None))
            return

        if path == "/api/attempts":
            scene = (qs.get("scene") or [""])[0].strip() or None
            self._send_json({"attempts": list_attempts(scene_id=scene)})
            return

        if path.startswith("/api/pk/"):
            rest = path[len("/api/pk/"):].strip("/")
            parts = rest.split("/")
            if len(parts) == 1 and parts[0]:
                chal = get_pk_challenge(parts[0])
                if not chal:
                    self._send_json({"detail": "PK challenge not found"}, status=HTTPStatus.NOT_FOUND)
                    return
                self._send_json(chal)
                return
            if len(parts) == 2 and parts[0] and parts[1] == "entries":
                self._send_json({"entries": list_pk_entries(parts[0])})
                return

        if path == "/api/tts":
            text = (qs.get("text") or [""])[0].strip()
            if not text or len(text) > 600:
                self._send_json({"detail": "text must be 1..600 characters"}, status=HTTPStatus.BAD_REQUEST)
                return
            try:
                speed = float((qs.get("speed") or ["1.0"])[0])
            except ValueError:
                speed = 1.0
            speed = max(0.65, min(1.15, speed))
            engine = (qs.get("engine") or ["auto"])[0]
            voice = (qs.get("voice") or [DEFAULT_VOICE_PROFILE])[0]

            result = synthesize_british_audio(
                text=text, speed=speed, preferred_engine=engine, voice_profile=voice
            )
            if result.get("status") == "audio":
                native_speed = float(result.get("native_speed", speed))
                engine_hdr = (
                    str(result.get("engine_label", "Eva"))
                    .replace("·", "-")
                    .encode("ascii", "ignore")
                    .decode("ascii")
                    .strip()
                    or "Eva"
                )
                self._send_bytes(
                    result["audio_bytes"],
                    result["media_type"],
                    status=HTTPStatus.OK,
                    extra_headers={
                        "X-TTS-Engine": engine_hdr,
                        "X-TTS-Native-Speed": f"{native_speed:.2f}",
                        "Cache-Control": "public, max-age=86400",
                    },
                    head_only=head_only,
                )
            else:
                self._send_json(result, status=HTTPStatus.OK)
            return

        self._send_json({"detail": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/attempts":
            raw = self._read_body(MAX_JSON_BYTES)
            if raw is None:
                return
            try:
                payload = json.loads(raw.decode("utf-8")) if raw else {}
            except Exception:
                self._send_json({"detail": "Invalid JSON body"}, status=HTTPStatus.BAD_REQUEST)
                return
            self._send_json(save_attempt(payload), status=HTTPStatus.CREATED)
            return

        if path == "/api/pk":
            raw = self._read_body(MAX_JSON_BYTES)
            if raw is None:
                return
            try:
                payload = json.loads(raw.decode("utf-8")) if raw else {}
            except Exception:
                self._send_json({"detail": "Invalid JSON body"}, status=HTTPStatus.BAD_REQUEST)
                return
            self._send_json(create_pk_challenge(payload), status=HTTPStatus.CREATED)
            return

        if path.startswith("/api/pk/") and path.endswith("/entries"):
            challenge_id = path[len("/api/pk/"):-len("/entries")].strip("/")
            raw = self._read_body(MAX_JSON_BYTES)
            if raw is None:
                return
            try:
                payload = json.loads(raw.decode("utf-8")) if raw else {}
            except Exception:
                self._send_json({"detail": "Invalid JSON body"}, status=HTTPStatus.BAD_REQUEST)
                return
            self._send_json(add_pk_entry(challenge_id, payload), status=HTTPStatus.CREATED)
            return

        if path == "/api/evaluate":
            raw = self._read_body(MAX_JSON_BYTES)
            if raw is None:
                return
            try:
                payload = json.loads(raw.decode("utf-8")) if raw else {}
            except Exception:
                self._send_json({"detail": "Invalid JSON body"}, status=HTTPStatus.BAD_REQUEST)
                return
            if not isinstance(payload, dict) or not str(payload.get("target_text", "")).strip():
                self._send_json({"detail": "target_text is required"}, status=HTTPStatus.BAD_REQUEST)
                return
            result = evaluate_reading(payload)
            result["asr_engine"] = get_asr_status()["label"]
            self._send_json(result)
            return

        if path == "/api/evaluate-audio":
            raw = self._read_body(MAX_AUDIO_BYTES + 256 * 1024)
            if raw is None:
                return
            content_type = self.headers.get("Content-Type", "")
            fields, files = _parse_multipart(content_type, raw)
            audio_entry = files.get("audio")
            target_text = fields.get("target_text", "").strip()
            if not audio_entry or not audio_entry[0]:
                self._send_json({"detail": "Empty audio upload"}, status=HTTPStatus.BAD_REQUEST)
                return
            if not target_text:
                self._send_json({"detail": "target_text is required"}, status=HTTPStatus.BAD_REQUEST)
                return

            audio_bytes, mime_type = audio_entry
            if len(audio_bytes) > MAX_AUDIO_BYTES:
                self._send_json({"detail": "Audio clip exceeds 6MB limit"}, status=HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
                return

            try:
                client_acoustics = json.loads(fields.get("acoustics_json", "{}") or "{}")
                if not isinstance(client_acoustics, dict):
                    client_acoustics = {}
            except Exception:
                client_acoustics = {}

            suffix = ".webm"
            mt = mime_type.lower()
            if "wav" in mt:
                suffix = ".wav"
            elif "mp4" in mt or "m4a" in mt:
                suffix = ".m4a"
            elif "ogg" in mt:
                suffix = ".ogg"

            with tempfile.NamedTemporaryFile(suffix=suffix, delete=True) as tmp:
                tmp.write(audio_bytes)
                tmp.flush()
                tmp_path = Path(tmp.name)
                asr_res = transcribe_audio_file(tmp_path, initial_prompt=target_text)
                spoken_field = fields.get("spoken_text", "").strip()
                final_spoken = asr_res["transcript"] or spoken_field
                try:
                    fallback_conf = float(fields.get("asr_confidence", "0") or 0)
                except ValueError:
                    fallback_conf = 0.0
                final_conf = asr_res["confidence"] if asr_res["asr_used"] else fallback_conf

                merged_acoustics = dict(client_acoustics)
                if not merged_acoustics or float(merged_acoustics.get("avg_rms", 0)) <= 0:
                    server_ac = extract_server_acoustics(tmp_path, target_text)
                    for k, v in server_ac.items():
                        merged_acoustics.setdefault(k, v)

            result = evaluate_reading(
                {
                    "passage_id": fields.get("passage_id", ""),
                    "target_text": target_text,
                    "spoken_text": final_spoken,
                    "asr_available": bool(asr_res["asr_used"] or spoken_field),
                    "asr_confidence": final_conf,
                    "acoustics": merged_acoustics,
                }
            )
            result["recognized_text"] = final_spoken
            result["asr_engine"] = asr_res["asr_engine"]
            result["asr_offline_used"] = asr_res["asr_used"]
            self._send_json(result)
            return

        self._send_json({"detail": "Not found"}, status=HTTPStatus.NOT_FOUND)


def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    host = "0.0.0.0" if os.environ.get("K_SERVICE") else "127.0.0.1"
    server = ThreadingHTTPServer((host, port), PowerUpHandler)
    print(f"PowerUp Speak listening on http://localhost:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
