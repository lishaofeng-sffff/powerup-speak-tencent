"""Natural Teenage-Girl & Kid-Friendly British-English TTS Service (MiniMax Speech 2.8 + China-Ready Fallbacks).

Primary Engine:
- MiniMax Speech 2.8 Turbo (speech-2.8-turbo) with natural, bright, lively teenage girl voices,
  persistent disk caching (data/tts_cache), and dual-region auto routing
  (China domestic api.minimaxi.com -> Global api.minimax.io).

Voice Profiles (Teenage Girl & Youthful British Timbres):
- eva (Default): Eva · Radiant Teen     -> MiniMax English_radiant_girl (natural, bright teen girl, 1.0x default)
- radiant:       Chloe · UK Bright Teen -> MiniMax custom UK teen voice (powerup_uk_teen_girl_v1)
- playful:       Bella · Playful Teen   -> MiniMax English_PlayfulGirl (upbeat, lively teenage girl)
- lovely:        Lily · Sweet Teen      -> MiniMax English_LovelyGirl (warm, sweet young girl)

Automatic Fallback Chain (when MINIMAX_API_KEY is unset or unavailable):
1. MiniMax Speech 2.8 HD (Studio LLM TTS, disk-cached -> 0 ongoing cost after cache warm)
2. Edge Studio Neural UK (en-GB-MaisieNeural / en-GB-LibbyNeural / en-GB-SoniaNeural, free)
3. Kokoro-82M local offline CPU neural TTS (Apache 2.0, bf_emma / bf_alice / bf_lily)
4. Alibaba CosyVoice / Qwen3-TTS (optional self-hosted endpoint)
5. MyShell MeloTTS EN-BR (MIT offline CPU backup)
6. Natural Browser en-GB fallback directive
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = BASE_DIR / "data"
DATA_DIR = Path(os.getenv("DATA_DIR", str(DEFAULT_DATA_DIR)))
CACHE_DIR = DATA_DIR / "tts_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
DESIGNED_VOICE_FILE = DATA_DIR / "minimax_voice.json"


def _load_dotenv_if_present() -> None:
    """Load key=value pairs from project .env without overriding already-set shell vars."""
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return
    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            key = k.strip()
            val = v.strip().strip('"').strip("'")
            if key and val and not os.environ.get(key):
                os.environ[key] = val
    except Exception:
        pass


_load_dotenv_if_present()

DEFAULT_VOICE_PROFILE = "eva"

VOICE_ALIASES: dict[str, str] = {
    "maisie": "eva",
    "libby": "playful",
    "sonia": "lovely",
    "chloe": "radiant",
    "bella": "playful",
    "lily": "lovely",
}

VOICE_PROFILES: dict[str, dict[str, Any]] = {
    "eva": {
        "id": "eva",
        "label": "Eva · Radiant Teen",
        "desc": "Natural, bright teenage girl voice — crisp flow & lively energy (Default)",
        "minimax_voice": "English_radiant_girl",
        "minimax_emotion": None,  # Auto prosody = most natural & breathable on Speech 2.8
        "minimax_pitch": 0,
        "edge_voice": "en-GB-LibbyNeural",
        "edge_pitch": "+0Hz",
        "kokoro_voice": "bf_alice",
        "cosy_prompt": "A natural, bright, cheerful teenage girl reading clearly with lively energy.",
        "default_speed": 1.0,
    },
    "radiant": {
        "id": "radiant",
        "label": "Chloe · UK Bright Teen",
        "desc": "Custom British 15yo girl — natural, light & cheerful London accent",
        "minimax_voice": "English_radiant_girl",
        "minimax_emotion": None,
        "minimax_pitch": 0,
        "edge_voice": "en-GB-MaisieNeural",
        "edge_pitch": "+0Hz",
        "kokoro_voice": "bf_emma",
        "cosy_prompt": "A natural, bright, cheerful British teenage girl speaking clearly and warmly.",
        "default_speed": 1.0,
    },
    "playful": {
        "id": "playful",
        "label": "Bella · Playful Teen",
        "desc": "Playful, sparkling teenage girl voice — bouncy rhythm & lively story tone",
        "minimax_voice": "English_PlayfulGirl",
        "minimax_emotion": "happy",
        "minimax_pitch": 0,
        "edge_voice": "en-GB-LibbyNeural",
        "edge_pitch": "+2Hz",
        "kokoro_voice": "bf_alice",
        "cosy_prompt": "A lively, playful British teenage girl reading a fun story with bright energy.",
        "default_speed": 1.0,
    },
    "lovely": {
        "id": "lovely",
        "label": "Lily · Sweet Teen",
        "desc": "Sweet, gentle teenage girl voice — calm clarity & warm storytelling",
        "minimax_voice": "English_LovelyGirl",
        "minimax_emotion": None,
        "minimax_pitch": 0,
        "edge_voice": "en-GB-SoniaNeural",
        "edge_pitch": "+1Hz",
        "kokoro_voice": "bf_lily",
        "cosy_prompt": "A sweet, gentle British teenage girl reading slowly and clearly for children.",
        "default_speed": 1.0,
    },
}

_EDGE_TTS_AVAILABLE: bool | None = None
_KOKORO_PIPELINE = None
_KOKORO_CHECKED = False
_MELO_MODEL = None
_MELO_CHECKED = False

# Runtime MiniMax connection state (never stores or exposes secret key values)
_MINIMAX_ACTIVE_HOST: str | None = None
_MINIMAX_LAST_ERROR: str = ""
_MINIMAX_COOLDOWN_UNTIL: float = 0.0
_MINIMAX_COOLDOWN_KEY_HASH: str = ""


def _get_designed_voice_id() -> str:
    """Return optional custom Voice Design ID saved by scripts/minimax_tools.py."""
    if not DESIGNED_VOICE_FILE.exists():
        return ""
    try:
        data = json.loads(DESIGNED_VOICE_FILE.read_text(encoding="utf-8"))
        return str(data.get("voice_id", "")).strip()
    except Exception:
        return ""


def _resolve_minimax_voice_id(profile: dict[str, Any]) -> str:
    """Resolve MiniMax voice_id: env override on default Eva, or custom UK design on Chloe."""
    if profile["id"] == DEFAULT_VOICE_PROFILE:
        env_voice = os.getenv("MINIMAX_VOICE_ID", "").strip()
        if env_voice:
            return env_voice
    if profile["id"] == "radiant":
        designed = _get_designed_voice_id()
        if designed:
            return designed
    return str(profile["minimax_voice"])


def _get_minimax_config() -> dict[str, Any]:
    api_key = (
        os.getenv("MINIMAX_TTS_API_KEY", "").strip()
        or os.getenv("MINIMAX_API_KEY", "").strip()
    )
    model = os.getenv("MINIMAX_MODEL", "speech-2.8-turbo").strip() or "speech-2.8-turbo"
    base_pref = os.getenv("MINIMAX_API_BASE", "auto").strip().rstrip("/")
    group_id = os.getenv("MINIMAX_GROUP_ID", "").strip()
    emotion_override = os.getenv("MINIMAX_EMOTION", "").strip()
    return {
        "api_key": api_key,
        "configured": bool(api_key),
        "model": model,
        "base_pref": base_pref or "auto",
        "group_id": group_id,
        "emotion_override": emotion_override,
    }


def _candidate_minimax_hosts(base_pref: str) -> list[str]:
    if base_pref and base_pref.lower() != "auto":
        return [base_pref]
    # China domestic endpoint first for low-latency Tencent Cloud deployments, then global
    hosts = ["https://api.minimaxi.com", "https://api.minimax.io"]
    if _MINIMAX_ACTIVE_HOST in hosts:
        hosts.remove(_MINIMAX_ACTIVE_HOST)
        hosts.insert(0, _MINIMAX_ACTIVE_HOST)
    return hosts


def _has_edge_tts() -> bool:
    global _EDGE_TTS_AVAILABLE
    if _EDGE_TTS_AVAILABLE is not None:
        return _EDGE_TTS_AVAILABLE
    try:
        import edge_tts  # type: ignore  # noqa: F401

        _EDGE_TTS_AVAILABLE = True
    except Exception:
        _EDGE_TTS_AVAILABLE = False
    return _EDGE_TTS_AVAILABLE


def _try_load_kokoro():
    global _KOKORO_PIPELINE, _KOKORO_CHECKED
    if _KOKORO_CHECKED:
        return _KOKORO_PIPELINE
    _KOKORO_CHECKED = True
    try:
        from kokoro import KPipeline  # type: ignore

        _KOKORO_PIPELINE = KPipeline(lang_code="b")  # 'b' = British English
    except Exception:
        _KOKORO_PIPELINE = None
    return _KOKORO_PIPELINE


def _try_load_melotts():
    global _MELO_MODEL, _MELO_CHECKED
    if _MELO_CHECKED:
        return _MELO_MODEL
    _MELO_CHECKED = True
    try:
        from melo.api import TTS  # type: ignore

        _MELO_MODEL = TTS(language="EN", device="cpu")
    except Exception:
        _MELO_MODEL = None
    return _MELO_MODEL


def normalize_voice_profile(voice_profile: str) -> dict[str, Any]:
    key = (voice_profile or DEFAULT_VOICE_PROFILE).strip().lower()
    key = VOICE_ALIASES.get(key, key)
    return VOICE_PROFILES.get(key, VOICE_PROFILES[DEFAULT_VOICE_PROFILE])


def get_voice_profiles() -> list[dict[str, Any]]:
    cfg = _get_minimax_config()
    out = []
    for v in VOICE_PROFILES.values():
        resolved_mm_id = _resolve_minimax_voice_id(v)
        out.append(
            {
                "id": v["id"],
                "label": v["label"],
                "desc": v["desc"],
                "default_speed": v["default_speed"],
                "minimax_voice_id": resolved_mm_id,
                "minimax_model": cfg["model"],
                "is_default": v["id"] == DEFAULT_VOICE_PROFILE,
            }
        )
    return out


def get_minimax_status() -> dict[str, Any]:
    cfg = _get_minimax_config()
    default_prof = VOICE_PROFILES[DEFAULT_VOICE_PROFILE]
    cooldown_remaining = max(0, int(_MINIMAX_COOLDOWN_UNTIL - time.time()))
    return {
        "configured": cfg["configured"],
        "model": cfg["model"],
        "default_voice_id": _resolve_minimax_voice_id(default_prof),
        "default_voice_label": default_prof["label"],
        "active_host": _MINIMAX_ACTIVE_HOST or (
            cfg["base_pref"] if cfg["base_pref"] != "auto" else "auto (api.minimaxi.com / api.minimax.io)"
        ),
        "custom_designed_voice": bool(_get_designed_voice_id()),
        "last_error": _MINIMAX_LAST_ERROR or None,
        "cooldown_sec": cooldown_remaining,
    }


def get_available_engines() -> list[dict[str, Any]]:
    mm_cfg = _get_minimax_config()
    has_minimax = mm_cfg["configured"]
    has_edge = _has_edge_tts()
    has_kokoro = _try_load_kokoro() is not None
    has_cosy = bool(os.getenv("COSYVOICE_API_URL"))
    has_melo = _try_load_melotts() is not None
    return [
        {
            "id": "minimax_speech",
            "name": f"MiniMax {mm_cfg['model']}",
            "origin": "China Studio LLM TTS · Teen Girl Voices",
            "accent": "Natural Bright Teen (Cached MP3)",
            "available": has_minimax,
            "default": has_minimax,
        },
        {
            "id": "neural_uk",
            "name": "Maisie & Libby Neural UK",
            "origin": "Free Studio Neural · Kid-Friendly Backup",
            "accent": "British English (en-GB)",
            "available": has_edge,
            "default": (not has_minimax and has_edge),
        },
        {
            "id": "kokoro_uk",
            "name": "Kokoro-82M UK Neural",
            "origin": "Apache 2.0 · Offline CPU",
            "accent": "British English (bf_emma / bf_alice)",
            "available": has_kokoro,
            "default": (not has_minimax and not has_edge and has_kokoro),
        },
        {
            "id": "cosyvoice_uk",
            "name": "CosyVoice / Qwen3-TTS",
            "origin": "China · Apache 2.0 Expressive",
            "accent": "British English (Storyteller)",
            "available": has_cosy,
            "default": (not has_minimax and not has_edge and not has_kokoro and has_cosy),
        },
        {
            "id": "melotts_en_br",
            "name": "MeloTTS EN-BR",
            "origin": "China · MIT Offline CPU",
            "accent": "British English (EN-BR)",
            "available": has_melo,
            "default": (
                not has_minimax and not has_edge and not has_kokoro and not has_cosy and has_melo
            ),
        },
    ]


def _synthesize_minimax_sync(
    text: str,
    speed: float,
    profile: dict[str, Any],
    out_path: Path,
) -> tuple[bool, str]:
    """Call MiniMax Synchronous Text-to-Speech (/v1/t2a_v2) and write 32kHz MP3 to disk."""
    global _MINIMAX_ACTIVE_HOST, _MINIMAX_LAST_ERROR
    global _MINIMAX_COOLDOWN_UNTIL, _MINIMAX_COOLDOWN_KEY_HASH

    cfg = _get_minimax_config()
    api_key = cfg["api_key"]
    if not api_key:
        return False, "MINIMAX_API_KEY not configured"

    key_hash = hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:12]
    if _MINIMAX_COOLDOWN_KEY_HASH == key_hash and time.time() < _MINIMAX_COOLDOWN_UNTIL:
        return False, _MINIMAX_LAST_ERROR or "MiniMax temporary cooldown"

    voice_id = _resolve_minimax_voice_id(profile)
    # MiniMax accepts speed in [0.5, 2.0]
    mm_speed = round(max(0.5, min(2.0, float(speed))), 2)
    emotion = cfg["emotion_override"] or profile.get("minimax_emotion")

    voice_setting: dict[str, Any] = {
        "voice_id": voice_id,
        "speed": mm_speed,
        "vol": 1.0,
        "pitch": int(profile.get("minimax_pitch", 0)),
    }
    if emotion:
        voice_setting["emotion"] = emotion

    payload: dict[str, Any] = {
        "model": cfg["model"],
        "text": text,
        "stream": False,
        "voice_setting": voice_setting,
        "audio_setting": {
            "sample_rate": 32000,
            "bitrate": 64000,
            "format": "mp3",
            "channel": 1,
        },
        "language_boost": "English",
        "text_normalization_mode": "basic",
        "output_format": "hex",
    }
    body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    auth_header = api_key if api_key.lower().startswith("bearer ") else f"Bearer {api_key}"

    last_err = ""
    auth_errors = 0
    hosts = _candidate_minimax_hosts(cfg["base_pref"])

    for host in hosts:
        url = f"{host}/v1/t2a_v2"
        if cfg["group_id"]:
            url = f"{url}?GroupId={urllib.parse.quote(cfg['group_id'])}"

        req = urllib.request.Request(
            url,
            data=body_bytes,
            headers={
                "Authorization": auth_header,
                "Content-Type": "application/json",
                "User-Agent": "PowerUpSpeak/2.2",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw = resp.read().decode("utf-8")
            parsed = json.loads(raw)
            base_resp = parsed.get("base_resp") or {}
            code = int(base_resp.get("status_code", -1))
            if code == 0:
                audio_hex = (parsed.get("data") or {}).get("audio") or ""
                if audio_hex:
                    audio_bytes = bytes.fromhex(audio_hex)
                    if len(audio_bytes) > 256:
                        out_path.write_bytes(audio_bytes)
                        _MINIMAX_ACTIVE_HOST = host
                        _MINIMAX_LAST_ERROR = ""
                        _MINIMAX_COOLDOWN_UNTIL = 0.0
                        return True, ""
                last_err = f"{host}: empty audio payload"
            else:
                msg = str(base_resp.get("status_msg", "unknown error"))
                last_err = f"{host} code={code}: {msg}"
                if code == 1002:
                    # Polite single retry on MiniMax RPM/concurrency throttle on the same host
                    time.sleep(1.6)
                    try:
                        with urllib.request.urlopen(req, timeout=20) as resp2:
                            parsed2 = json.loads(resp2.read().decode("utf-8"))
                        br2 = parsed2.get("base_resp") or {}
                        if int(br2.get("status_code", -1)) == 0:
                            audio_hex2 = (parsed2.get("data") or {}).get("audio") or ""
                            if audio_hex2:
                                audio_bytes2 = bytes.fromhex(audio_hex2)
                                if len(audio_bytes2) > 256:
                                    out_path.write_bytes(audio_bytes2)
                                    _MINIMAX_ACTIVE_HOST = host
                                    _MINIMAX_LAST_ERROR = ""
                                    _MINIMAX_COOLDOWN_UNTIL = 0.0
                                    return True, ""
                    except Exception:
                        pass
                    if _MINIMAX_ACTIVE_HOST == host:
                        break
                elif code in (1004, 1008, 2049):
                    auth_errors += 1
        except urllib.error.HTTPError as exc:
            last_err = f"{host} HTTP {exc.code}"
            if exc.code in (401, 403):
                auth_errors += 1
        except Exception as exc:
            last_err = f"{host} {type(exc).__name__}"

    _MINIMAX_LAST_ERROR = last_err
    # If all candidate hosts rejected auth/quota, back off briefly so fallback stays instant
    if auth_errors >= len(hosts) and hosts:
        _MINIMAX_COOLDOWN_KEY_HASH = key_hash
        _MINIMAX_COOLDOWN_UNTIL = time.time() + 45.0
    return False, last_err


def _synthesize_edge_tts_sync(text: str, speed: float, voice: str, pitch: str, out_path: Path) -> bool:
    try:
        import edge_tts  # type: ignore

        pct = max(-35, min(20, int(round((speed - 1.0) * 100))))
        rate_str = f"{pct:+d}%"

        async def _run() -> None:
            comm = edge_tts.Communicate(text, voice, rate=rate_str, pitch=pitch)
            await comm.save(str(out_path))

        try:
            loop = asyncio.get_running_loop()
            if loop.is_running():
                new_loop = asyncio.new_event_loop()
                try:
                    new_loop.run_until_complete(_run())
                finally:
                    new_loop.close()
        except RuntimeError:
            asyncio.run(_run())

        return out_path.exists() and out_path.stat().st_size > 256
    except Exception:
        return False


def _synthesize_kokoro_sync(text: str, speed: float, voice: str, out_path: Path) -> bool:
    pipe = _try_load_kokoro()
    if pipe is None:
        return False
    try:
        import numpy as np  # type: ignore
        import soundfile as sf  # type: ignore

        chunks = []
        for _, _, audio in pipe(text, voice=voice, speed=speed):
            chunks.append(audio)
        if not chunks:
            return False
        full = np.concatenate(chunks)
        sf.write(str(out_path), full, 24000)
        return out_path.exists() and out_path.stat().st_size > 256
    except Exception:
        return False


def _minimax_cache_path(model: str, voice_id: str, emotion: str, profile_id: str, speed: float, clean_text: str) -> Path:
    mm_hash = hashlib.sha256(
        f"minimax:{model}:{voice_id}:{emotion}:{speed:.2f}:{clean_text}".encode("utf-8")
    ).hexdigest()[:24]
    return CACHE_DIR / f"minimax_{profile_id}_{mm_hash}.mp3"


def _find_cached_minimax_path(
    primary_model: str,
    voice_id: str,
    emotion: str,
    profile_id: str,
    speed: float,
    clean_text: str,
    allow_legacy_hd: bool = True,
) -> Path | None:
    models = [primary_model]
    if allow_legacy_hd and "speech-2.8-hd" not in models:
        models.append("speech-2.8-hd")
    for m in models:
        p = _minimax_cache_path(m, voice_id, emotion, profile_id, speed, clean_text)
        if p.exists() and p.stat().st_size > 256:
            return p
    return None


def has_cached_eva_passage(sentences: list[str]) -> bool:
    """Return True if every sentence in the passage has a cached Eva 1.0x MiniMax MP3."""
    if not sentences:
        return False
    cfg = _get_minimax_config()
    profile = VOICE_PROFILES[DEFAULT_VOICE_PROFILE]
    mm_voice_id = _resolve_minimax_voice_id(profile)
    mm_emotion = cfg["emotion_override"] or profile.get("minimax_emotion") or "auto"
    for sent in sentences:
        clean = " ".join(str(sent).strip().split())
        if not clean:
            continue
        if not _find_cached_minimax_path(cfg["model"], mm_voice_id, mm_emotion, profile["id"], 1.0, clean):
            return False
    return True


def synthesize_british_audio(
    text: str,
    speed: float = 1.0,
    preferred_engine: str = "auto",
    voice_profile: str = DEFAULT_VOICE_PROFILE,
) -> dict[str, Any]:
    """Return studio-quality audio bytes (disk-cached) or natural client fallback."""
    clean_text = " ".join(text.strip().split())
    if not clean_text:
        return {"status": "error", "message": "Empty text"}

    speed = max(0.65, min(1.15, float(speed)))
    profile = normalize_voice_profile(voice_profile)
    env_pref = os.getenv("TTS_ENGINE", "auto").strip().lower()
    mode = env_pref if preferred_engine == "auto" else preferred_engine.strip().lower()

    # 1. MiniMax Speech 2.8 Turbo (Primary — check permanent disk cache FIRST even without runtime API key)
    mm_cfg = _get_minimax_config()
    if mode in ("auto", "minimax", "minimax_speech"):
        mm_voice_id = _resolve_minimax_voice_id(profile)
        mm_emotion = mm_cfg["emotion_override"] or profile.get("minimax_emotion") or "auto"
        mm_path = _minimax_cache_path(
            mm_cfg["model"], mm_voice_id, mm_emotion, profile["id"], speed, clean_text
        )

        # When API key is configured, prefer exact primary model cache; when unconfigured, also reuse bundled HD cache
        cached_exact = _find_cached_minimax_path(
            mm_cfg["model"],
            mm_voice_id,
            mm_emotion,
            profile["id"],
            speed,
            clean_text,
            allow_legacy_hd=not mm_cfg["configured"],
        )
        if cached_exact is not None:
            return {
                "status": "audio",
                "audio_bytes": cached_exact.read_bytes(),
                "media_type": "audio/mpeg",
                "engine": "minimax_speech",
                "engine_label": f"{profile['label']} · MiniMax 2.8 Turbo",
                "voice_id": mm_voice_id,
                "native_speed": speed,
                "cached": True,
            }

        # Reuse native 1.0x studio MP3 when slower pace (e.g. 0.8x) is requested and uncached
        if abs(speed - 1.0) > 0.01:
            cached_1x = _find_cached_minimax_path(
                mm_cfg["model"],
                mm_voice_id,
                mm_emotion,
                profile["id"],
                1.0,
                clean_text,
                allow_legacy_hd=not mm_cfg["configured"],
            )
            if cached_1x is not None:
                return {
                    "status": "audio",
                    "audio_bytes": cached_1x.read_bytes(),
                    "media_type": "audio/mpeg",
                    "engine": "minimax_speech",
                    "engine_label": f"{profile['label']} · MiniMax 2.8 Turbo",
                    "voice_id": mm_voice_id,
                    "native_speed": 1.0,
                    "cached": True,
                }

        if mm_cfg["configured"]:
            ok, _ = _synthesize_minimax_sync(clean_text, speed, profile, mm_path)
            if ok:
                return {
                    "status": "audio",
                    "audio_bytes": mm_path.read_bytes(),
                    "media_type": "audio/mpeg",
                    "engine": "minimax_speech",
                    "engine_label": f"{profile['label']} · MiniMax 2.8 Turbo",
                    "voice_id": mm_voice_id,
                    "native_speed": speed,
                    "cached": False,
                }

    cache_key = hashlib.sha256(
        f"{mode}:{profile['id']}:{speed:.2f}:{clean_text}".encode("utf-8")
    ).hexdigest()[:24]

    # 2. Natural Studio Neural UK Voices (Free backup)
    if mode in ("auto", "neural_uk", "edge", "edge_uk") and _has_edge_tts():
        edge_path = CACHE_DIR / f"neural_{profile['id']}_{cache_key}.mp3"
        if edge_path.exists() and edge_path.stat().st_size > 256:
            return {
                "status": "audio",
                "audio_bytes": edge_path.read_bytes(),
                "media_type": "audio/mpeg",
                "engine": "neural_uk",
                "engine_label": f"{profile['label']} · Neural UK",
            }
        if _synthesize_edge_tts_sync(
            clean_text, speed, profile["edge_voice"], profile["edge_pitch"], edge_path
        ):
            return {
                "status": "audio",
                "audio_bytes": edge_path.read_bytes(),
                "media_type": "audio/mpeg",
                "engine": "neural_uk",
                "engine_label": f"{profile['label']} · Neural UK",
            }

    # 3. Local Offline Kokoro-82M British Neural (Apache 2.0, CPU)
    if mode in ("auto", "kokoro_uk", "kokoro"):
        kokoro_path = CACHE_DIR / f"kokoro_{profile['id']}_{cache_key}.wav"
        if kokoro_path.exists() and kokoro_path.stat().st_size > 256:
            return {
                "status": "audio",
                "audio_bytes": kokoro_path.read_bytes(),
                "media_type": "audio/wav",
                "engine": "kokoro_uk",
                "engine_label": f"{profile['label']} · Kokoro Offline",
            }
        if _synthesize_kokoro_sync(clean_text, speed, profile["kokoro_voice"], kokoro_path):
            return {
                "status": "audio",
                "audio_bytes": kokoro_path.read_bytes(),
                "media_type": "audio/wav",
                "engine": "kokoro_uk",
                "engine_label": f"{profile['label']} · Kokoro Offline",
            }

    # 4. Alibaba CosyVoice / Qwen3-TTS (Optional self-hosted endpoint)
    cosy_url = os.getenv("COSYVOICE_API_URL", "").strip()
    if mode in ("auto", "cosyvoice_uk", "cosyvoice") and cosy_url:
        cosy_path = CACHE_DIR / f"cosy_{profile['id']}_{cache_key}.mp3"
        if cosy_path.exists() and cosy_path.stat().st_size > 256:
            return {
                "status": "audio",
                "audio_bytes": cosy_path.read_bytes(),
                "media_type": "audio/mpeg",
                "engine": "cosyvoice_uk",
                "engine_label": f"{profile['label']} · CosyVoice CN",
            }
        try:
            payload = urllib.parse.urlencode(
                {
                    "text": clean_text,
                    "voice": profile["id"],
                    "instruct": profile["cosy_prompt"],
                    "speed": f"{speed:.2f}",
                }
            ).encode("utf-8")
            req = urllib.request.Request(
                cosy_url,
                data=payload,
                headers={"User-Agent": "PowerUpSpeak/2.2"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=6) as resp:
                data = resp.read()
                if len(data) > 256:
                    cosy_path.write_bytes(data)
                    return {
                        "status": "audio",
                        "audio_bytes": data,
                        "media_type": resp.headers.get("Content-Type", "audio/mpeg"),
                        "engine": "cosyvoice_uk",
                        "engine_label": f"{profile['label']} · CosyVoice CN",
                    }
        except Exception:
            pass

    # 5. Local MyShell MeloTTS EN-BR (Chinese MIT offline CPU backup)
    if mode in ("auto", "melotts_en_br", "melotts"):
        melo = _try_load_melotts()
        if melo is not None:
            wav_path = CACHE_DIR / f"melo_{cache_key}.wav"
            if not wav_path.exists():
                spk = melo.hps.data.spk2id
                br_id = spk.get("EN-BR", spk.get("EN-Default", 0))
                melo.tts_to_file(clean_text, br_id, str(wav_path), speed=speed)
            return {
                "status": "audio",
                "audio_bytes": wav_path.read_bytes(),
                "media_type": "audio/wav",
                "engine": "melotts_en_br",
                "engine_label": "MeloTTS EN-BR (CN Offline)",
            }

    # 6. Graceful natural browser en-GB fallback
    return {
        "status": "client_fallback",
        "voice_profile": profile["id"],
        "engine": "browser_neural_uk",
        "engine_label": f"{profile['label']} · UK Voice",
        "fallback_lang": "en-GB",
        "text": clean_text,
        "speed": speed,
    }
