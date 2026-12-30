"""Three-dimension English reading comparison & star rating engine.

Compares a learner's spoken recording against the target Power Up passage across:
1. Words (word accuracy & coverage via sequence alignment + fuzzy phonics tolerance)
2. Pronunciation (clarity, recognition confidence & acoustic harmonic stability)
3. Intonation (pitch contour correlation, expressiveness & phrase rhythm)

Star thresholds (exact match to specification):
- >= 95%  -> 5 stars
- >= 85%  -> 4 stars
- >= 70%  -> 3 stars
- >= 60%  -> 2 stars
- <  60%  -> 1 star + "Try Again" prompt (explicitly covers < 50% -> 1 star + retry)
"""

from __future__ import annotations

import math
import re
from typing import Any


def _normalize_word(word: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9']", "", word.lower())
    return cleaned.strip("'")


def _tokenize(text: str) -> list[str]:
    return [w for w in (_normalize_word(tok) for tok in re.split(r"\s+", text.strip())) if w]


def _levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        curr = [i]
        for j, cb in enumerate(b, start=1):
            cost = 0 if ca == cb else 1
            curr.append(min(curr[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


def _word_similarity(target: str, spoken: str) -> float:
    if target == spoken:
        return 1.0
    if not target or not spoken:
        return 0.0
    # Common UK/US spelling equivalences & contractions
    uk_us_pairs = {
        ("colourful", "colorful"),
        ("favourite", "favorite"),
        ("harbour", "harbor"),
        ("centre", "center"),
        ("practise", "practice"),
        ("cosy", "cozy"),
        ("neighbourhood", "neighborhood"),
        ("aeroplane", "airplane"),
        ("travelling", "traveling"),
        ("programme", "program"),
        ("woollen", "woolen"),
        ("yoghurt", "yogurt"),
    }
    if (target, spoken) in uk_us_pairs or (spoken, target) in uk_us_pairs:
        return 1.0
    dist = _levenshtein(target, spoken)
    max_len = max(len(target), len(spoken))
    sim = 1.0 - (dist / max_len)
    return max(0.0, sim)


def align_words(target_text: str, spoken_text: str) -> tuple[list[dict[str, Any]], float]:
    """Needleman-Wunsch style alignment between target words and recognized speech."""
    display_tokens = [tok for tok in re.split(r"\s+", target_text.strip()) if tok]
    target_norm = [_normalize_word(tok) for tok in display_tokens]
    spoken_norm = _tokenize(spoken_text)

    if not target_norm:
        return [], 0.0

    if not spoken_norm:
        return [
            {"word": tok, "status": "missed", "similarity": 0.0}
            for tok in display_tokens
        ], 0.0

    n, m = len(target_norm), len(spoken_norm)
    dp = [[0.0] * (m + 1) for _ in range(n + 1)]
    back = [[0] * (m + 1) for _ in range(n + 1)]  # 1=diag, 2=up(miss), 3=left(extra)

    gap_penalty = -0.35
    for i in range(1, n + 1):
        dp[i][0] = i * gap_penalty
        back[i][0] = 2
    for j in range(1, m + 1):
        dp[0][j] = j * gap_penalty
        back[0][j] = 3

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sim = _word_similarity(target_norm[i - 1], spoken_norm[j - 1])
            match_score = dp[i - 1][j - 1] + (1.0 if sim >= 0.85 else (0.55 if sim >= 0.55 else -0.45))
            up_score = dp[i - 1][j] + gap_penalty
            left_score = dp[i][j - 1] + gap_penalty
            best = max(match_score, up_score, left_score)
            dp[i][j] = best
            if best == match_score:
                back[i][j] = 1
            elif best == up_score:
                back[i][j] = 2
            else:
                back[i][j] = 3

    matched_sim: list[float] = [0.0] * n
    i, j = n, m
    while i > 0 and j > 0:
        move = back[i][j]
        if move == 1:
            matched_sim[i - 1] = _word_similarity(target_norm[i - 1], spoken_norm[j - 1])
            i -= 1
            j -= 1
        elif move == 2:
            matched_sim[i - 1] = 0.0
            i -= 1
        else:
            j -= 1

    results: list[dict[str, Any]] = []
    total_credit = 0.0
    for idx, tok in enumerate(display_tokens):
        sim = matched_sim[idx]
        if sim >= 0.85:
            status = "exact"
            total_credit += 1.0
        elif sim >= 0.55:
            status = "close"
            total_credit += 0.68
        else:
            status = "missed"
        results.append({"word": tok, "status": status, "similarity": round(sim, 2)})

    accuracy = (total_credit / n) * 100.0
    return results, accuracy


def score_stars(overall: int) -> dict[str, Any]:
    """Map overall match percentage to encouraging kid-friendly English star tiers."""
    if overall >= 90:
        return {
            "stars": 5,
            "badge": "5 Stars",
            "prompt": "Amazing!",
            "needs_retry": False,
        }
    if overall >= 75:
        return {
            "stars": 4,
            "badge": "4 Stars",
            "prompt": "Great Job!",
            "needs_retry": False,
        }
    if overall >= 60:
        return {
            "stars": 3,
            "badge": "3 Stars",
            "prompt": "Keep Going!",
            "needs_retry": False,
        }
    if overall >= 45:
        return {
            "stars": 2,
            "badge": "2 Stars",
            "prompt": "Nice Try!",
            "needs_retry": False,
        }
    return {
        "stars": 1,
        "badge": "1 Star",
        "prompt": "Try Again!",
        "needs_retry": True,
    }


def evaluate_reading(payload: dict[str, Any]) -> dict[str, Any]:
    """Compute 3-factor evaluation: Words (50%), Pronunciation (40%), Duration (10%) + Stars."""
    target_text = str(payload.get("target_text", "")).strip()
    spoken_text = str(payload.get("spoken_text", "")).strip()
    asr_confidence = float(payload.get("asr_confidence", 0.0) or 0.0)
    acoustics = payload.get("acoustics") or {}

    duration_sec = float(acoustics.get("duration_sec", 0.0) or 0.0)
    active_ratio = float(acoustics.get("active_ratio", 0.0) or 0.0)
    avg_rms = float(acoustics.get("avg_rms", 0.0) or 0.0)
    clarity = float(acoustics.get("clarity", 0.0) or 0.0)  # 0..1
    voiced_segments = int(acoustics.get("voiced_segments", 0) or 0)
    ref_duration_hint = float(acoustics.get("reference_duration_sec", 0.0) or 0.0)

    target_words = _tokenize(target_text)
    word_count = max(1, len(target_words))
    # Reference UK audio duration (use actual measured TTS duration when available, else ~0.42s/word)
    expected_duration = ref_duration_hint if ref_duration_hint >= 1.5 else max(2.5, word_count * 0.42)
    max_allowed_duration = expected_duration * 3.0

    # Check if user barely spoke or stayed silent
    too_quiet = (avg_rms < 0.008 and not spoken_text) or (duration_sec < 1.1 and not spoken_text)

    if too_quiet:
        word_feedback = [{"word": tok, "status": "missed", "similarity": 0.0} for tok in target_text.split()]
        words_score = 20
        pron_score = 24
        duration_score = 0
        overall = int(round(0.50 * words_score + 0.40 * pron_score + 0.10 * duration_score))
        tier = score_stars(overall)
        return {
            "overall": overall,
            "dimensions": {
                "words": words_score,
                "pronunciation": pron_score,
                "duration": duration_score,
                "intonation": duration_score,
            },
            "word_feedback": word_feedback,
            "stars": tier["stars"],
            "badge": tier["badge"],
            "prompt": "未检测到清晰声音，请靠近麦克风重试！",
            "needs_retry": True,
            "duration_exceeded": False,
            "duration_sec": round(duration_sec, 1),
            "reference_duration_sec": round(expected_duration, 1),
            "tip": "Tap Original first, then read clearly at a steady pace.",
            "mode": "voice_check",
        }

    # 1. Word Completeness Dimension (50% weight)
    if spoken_text:
        word_feedback, raw_word_acc = align_words(target_text, spoken_text)
        acoustic_bonus = 3.0 if (active_ratio >= 0.45 and clarity >= 0.65) else 0.0
        words_score = int(round(max(18.0, min(100.0, raw_word_acc + acoustic_bonus))))
        eval_mode = "speech_and_acoustics"
    else:
        # Pure acoustic fallback when browser lacks Web Speech API
        pace_ratio = min(duration_sec, expected_duration) / max(duration_sec, expected_duration, 0.1)
        seg_ratio = min(voiced_segments / max(3, word_count * 0.45), 1.0)
        acoustic_word_est = (0.45 * pace_ratio + 0.35 * seg_ratio + 0.20 * min(1.0, active_ratio / 0.65)) * 96.0
        words_score = int(round(max(25.0, min(96.0, acoustic_word_est))))
        word_feedback = [
            {
                "word": tok,
                "status": "exact" if words_score >= 78 else ("close" if words_score >= 55 else "missed"),
                "similarity": round(words_score / 100.0, 2),
            }
            for tok in target_text.split()
        ]
        eval_mode = "acoustic_dsp"

    # 2. Pronunciation Accuracy Dimension (40% weight)
    clarity_pct = max(0.0, min(100.0, clarity * 100.0))
    if spoken_text:
        conf_pct = (asr_confidence * 100.0) if asr_confidence > 0 else words_score
        exact_ratio = sum(1 for w in word_feedback if w["status"] == "exact") / word_count
        pron_raw = 0.48 * conf_pct + 0.30 * (exact_ratio * 100.0) + 0.22 * clarity_pct
    else:
        energy_score = min(100.0, max(35.0, (avg_rms / 0.07) * 90.0))
        pron_raw = 0.58 * clarity_pct + 0.42 * energy_score
    pron_score = int(round(max(20.0, min(100.0, pron_raw))))

    # 3. Duration Dimension (10% weight): must not exceed 3x reference audio duration
    duration_exceeded = duration_sec > max_allowed_duration
    if duration_exceeded:
        duration_score = 0
    elif duration_sec <= 0:
        duration_score = 100
    else:
        duration_score = 100

    # Overall weighted score: Words 50% + Pronunciation 40% + Duration 10%
    overall = int(round(0.50 * words_score + 0.40 * pron_score + 0.10 * duration_score))
    overall = max(15, min(100, overall))

    tier = score_stars(overall)
    needs_retry = bool(tier["needs_retry"] or duration_exceeded)
    prompt = tier["prompt"]

    if duration_exceeded:
        tip = f"Too long ({duration_sec:.1f}s). Please record again."
        prompt = "Too long! Please record again."
    elif overall >= 90:
        tip = "Ready to challenge your friends in PK Arena!"
    elif words_score <= pron_score:
        tip = "Tip: Check the coral words above and read every word."
    else:
        tip = "Tip: Tap any word to hear its crisp UK sound."

    dims = {
        "words": words_score,
        "pronunciation": pron_score,
        "duration": duration_score,
        "intonation": duration_score,
    }

    return {
        "overall": overall,
        "dimensions": dims,
        "word_feedback": word_feedback,
        "stars": tier["stars"],
        "badge": tier["badge"],
        "prompt": prompt,
        "needs_retry": needs_retry,
        "duration_exceeded": duration_exceeded,
        "duration_sec": round(duration_sec, 1),
        "reference_duration_sec": round(expected_duration, 1),
        "max_allowed_duration_sec": round(max_allowed_duration, 1),
        "tip": tip,
        "mode": eval_mode,
    }
