"""Offline China-friendly English Speech Recognition (ASR) & Audio Decoder.

Removes dependency on Google's Web Speech API (which is blocked in mainland China
and unsupported in WeChat's in-app browser).

Priority chain:
1. faster-whisper (base.en / small.en, int8 CPU, MIT, downloads via HF_ENDPOINT mirror)
2. Alibaba FunASR / SenseVoiceSmall (Apache 2.0, ModelScope mirror native in China)
3. Pure server-side acoustic PCM decoder (PyAV / wave) + graceful fallback when ASR
   weights are not installed yet.
"""

from __future__ import annotations

import math
import os
import struct
import wave
from pathlib import Path
from typing import Any

_ASR_ENGINE_CACHE: dict[str, Any] = {"checked": False, "name": "acoustic_dsp", "model": None}


def _load_asr_engine() -> dict[str, Any]:
    if _ASR_ENGINE_CACHE["checked"]:
        return _ASR_ENGINE_CACHE

    _ASR_ENGINE_CACHE["checked"] = True
    preferred = os.getenv("ASR_ENGINE", "auto").strip().lower()

    # 1. faster-whisper (CPU int8, fast & accurate for kid British English)
    if preferred in ("auto", "whisper", "faster-whisper"):
        try:
            from faster_whisper import WhisperModel  # type: ignore

            model_size = os.getenv("WHISPER_MODEL", "base.en")
            download_root = os.getenv("ASR_CACHE_DIR", str(Path(os.getenv("DATA_DIR", "/tmp/powerup_data")) / "models"))
            Path(download_root).mkdir(parents=True, exist_ok=True)
            model = WhisperModel(
                model_size,
                device="cpu",
                compute_type="int8",
                download_root=download_root,
            )
            _ASR_ENGINE_CACHE.update(
                {
                    "name": "faster_whisper",
                    "label": f"Faster-Whisper ({model_size})",
                    "origin": "Offline CPU · Open-Source",
                    "model": model,
                }
            )
            return _ASR_ENGINE_CACHE
        except Exception:
            pass

    # 2. Alibaba FunASR / SenseVoiceSmall (China native ModelScope)
    if preferred in ("auto", "funasr", "sensevoice"):
        try:
            from funasr import AutoModel  # type: ignore

            model = AutoModel(
                model=os.getenv("FUNASR_MODEL", "iic/SenseVoiceSmall"),
                device="cpu",
                disable_update=True,
            )
            _ASR_ENGINE_CACHE.update(
                {
                    "name": "funasr_sensevoice",
                    "label": "SenseVoice (Alibaba FunASR)",
                    "origin": "China · Offline Open-Source",
                    "model": model,
                }
            )
            return _ASR_ENGINE_CACHE
        except Exception:
            pass

    _ASR_ENGINE_CACHE.update(
        {
            "name": "acoustic_dsp",
            "label": "Acoustic DSP + Browser Fallback",
            "origin": "Lightweight Mode (Install faster-whisper for Offline ASR)",
            "model": None,
        }
    )
    return _ASR_ENGINE_CACHE


def get_asr_status() -> dict[str, Any]:
    eng = _load_asr_engine()
    return {
        "engine": eng["name"],
        "label": eng.get("label", "Acoustic DSP"),
        "origin": eng.get("origin", "Lightweight Mode"),
        "offline_asr_ready": eng["model"] is not None,
    }


def transcribe_audio_file(audio_path: Path, initial_prompt: str = "") -> dict[str, Any]:
    """Run offline ASR if available; returns transcript, confidence, and engine label."""
    eng = _load_asr_engine()
    model = eng.get("model")

    if eng["name"] == "faster_whisper" and model is not None:
        try:
            segments, _info = model.transcribe(
                str(audio_path),
                language="en",
                beam_size=3,
                vad_filter=True,
                word_timestamps=True,
                initial_prompt=initial_prompt[:220] if initial_prompt else None,
            )
            texts: list[str] = []
            confs: list[float] = []
            for seg in segments:
                if seg.text:
                    texts.append(seg.text.strip())
                if getattr(seg, "words", None):
                    for w in seg.words:
                        prob = getattr(w, "probability", None)
                        if isinstance(prob, (int, float)) and prob > 0:
                            confs.append(float(prob))
                elif isinstance(getattr(seg, "avg_logprob", None), (int, float)):
                    confs.append(max(0.15, min(0.99, math.exp(seg.avg_logprob))))

            transcript = " ".join(texts).strip()
            avg_conf = (sum(confs) / len(confs)) if confs else (0.85 if transcript else 0.0)
            return {
                "transcript": transcript,
                "confidence": round(avg_conf, 3),
                "asr_engine": eng["label"],
                "asr_used": True,
            }
        except Exception:
            pass

    if eng["name"] == "funasr_sensevoice" and model is not None:
        try:
            res = model.generate(input=str(audio_path), language="en", use_itn=True)
            if res and isinstance(res, list):
                raw_text = str(res[0].get("text", "")).strip()
                # Strip SenseVoice emotion/language tags like <|en|><|NEUTRAL|>
                import re

                cleaned = re.sub(r"<\|[^|]+\|>", "", raw_text).strip()
                return {
                    "transcript": cleaned,
                    "confidence": 0.88 if cleaned else 0.0,
                    "asr_engine": eng["label"],
                    "asr_used": True,
                }
        except Exception:
            pass

    return {
        "transcript": "",
        "confidence": 0.0,
        "asr_engine": eng.get("label", "Acoustic DSP"),
        "asr_used": False,
    }


def extract_server_acoustics(audio_path: Path, target_text: str) -> dict[str, Any]:
    """Decode WAV/WebM/MP4 audio on server (via PyAV or stdlib wave) to compute real acoustics."""
    samples: list[float] = []
    sample_rate = 16000

    # Try PyAV first (handles webm/opus, m4a/mp4, wav, mp3 natively with zero external CLI calls)
    try:
        import av  # type: ignore

        with av.open(str(audio_path)) as container:
            stream = next((s for s in container.streams if s.type == "audio"), None)
            if stream is not None:
                resampler = av.AudioResampler(format="flt", layout="mono", rate=16000)
                for frame in container.decode(stream):
                    for rf in resampler.resample(frame):
                        arr = rf.to_ndarray()
                        samples.extend(arr.flatten().tolist())
                sample_rate = 16000
    except Exception:
        samples = []

    # Fallback: stdlib wave for 16-bit PCM WAV files
    if not samples and audio_path.suffix.lower() == ".wav":
        try:
            with wave.open(str(audio_path), "rb") as wf:
                sample_rate = wf.getframerate()
                n_ch = wf.getnchannels()
                sw = wf.getsampwidth()
                raw = wf.readframes(wf.getnframes())
                if sw == 2:
                    total_vals = len(raw) // 2
                    ints = struct.unpack(f"<{total_vals}h", raw)
                    samples = [ints[i] / 32768.0 for i in range(0, total_vals, n_ch)]
        except Exception:
            samples = []

    if len(samples) < 400:
        return {}

    duration_sec = len(samples) / float(sample_rate)
    frame_size = max(160, int(sample_rate * 0.032))
    hop = max(80, int(sample_rate * 0.016))

    rms_sum = 0.0
    active_frames = 0
    total_frames = 0
    voiced_segments = 0
    prev_voiced = False

    # Sub-sample pitch estimation for fast pure-Python CPU execution
    min_lag = max(20, int(sample_rate / 420))
    max_lag = min(frame_size // 2 - 1, int(sample_rate / 85))
    f0_vals: list[float] = []
    clarity_vals: list[float] = []

    for pos in range(0, len(samples) - frame_size, hop):
        total_frames += 1
        frame = samples[pos : pos + frame_size]
        energy = sum(x * x for x in frame)
        rms = math.sqrt(energy / frame_size)
        rms_sum += rms
        voiced = rms > 0.014
        if voiced:
            active_frames += 1
            if not prev_voiced:
                voiced_segments += 1
            if total_frames % 2 == 0 and energy > 1e-6 and max_lag > min_lag:
                best_lag = -1
                best_corr = 0.0
                for lag in range(min_lag, max_lag, 3):
                    dot = 0.0
                    for k in range(0, frame_size - lag, 2):
                        dot += frame[k] * frame[k + lag]
                    nc = (dot * 2.0) / energy
                    if nc > best_corr:
                        best_corr = nc
                        best_lag = lag
                if best_lag > 0 and best_corr >= 0.25:
                    f0_vals.append(sample_rate / float(best_lag))
                    clarity_vals.append(min(1.0, best_corr))
        prev_voiced = voiced

    avg_rms = rms_sum / max(1, total_frames)
    active_ratio = active_frames / max(1, total_frames)
    clarity = (sum(clarity_vals) / len(clarity_vals)) if clarity_vals else (0.55 if active_ratio > 0.2 else 0.22)

    pitch_range_st = 0.0
    if len(f0_vals) >= 4:
        sf = sorted(f0_vals)
        lo = sf[int(len(sf) * 0.12)]
        hi = sf[int(len(sf) * 0.88)]
        pitch_range_st = max(0.0, 12.0 * math.log2(max(hi, lo + 1.0) / max(lo, 60.0)))

    word_count = max(1, len(target_text.split()))
    expected_sec = max(3.5, word_count * 0.42)
    pace_match = min(duration_sec, expected_sec) / max(duration_sec, expected_sec, 0.1)
    rhythm_match = min(1.0, 0.58 * pace_match + 0.42 * min(1.0, active_ratio / 0.58))

    return {
        "duration_sec": round(duration_sec, 2),
        "active_ratio": round(active_ratio, 3),
        "avg_rms": round(avg_rms, 4),
        "clarity": round(clarity, 3),
        "pitch_range_semitones": round(pitch_range_st, 2),
        "pitch_correlation": round(min(0.95, 0.62 + clarity * 0.30), 3),
        "rhythm_match": round(rhythm_match, 3),
        "voiced_segments": voiced_segments,
    }
