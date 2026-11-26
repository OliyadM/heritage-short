"""Speak each shot with Gemini TTS and store the measured duration."""

from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.request
import wave
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from pipeline.common import (
    ROOT,
    cache_hit,
    cache_key,
    load_storyboard,
    log_call,
    validate_storyboard,
)

MODEL = "gemini-3.8-flash-tts"
VOICE = "Kore"
STYLE = "calm"
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
NARRATION_DIR = ROOT / "outputs" / "narration"
TIMEOUT_S = 120


def target_seconds(story_duration: float, narration_seconds: float) -> float:
    """Shot length is the storyboard value, unless the voice needs longer."""
    return max(story_duration, narration_seconds + 0.8)


def cache_is_current(meta: dict | None, wav_path: Path, key: str) -> bool:
    if not meta or meta.get("input_hash") != key:
        return False
    return cache_hit(wav_path)


def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as handle:
        frames = handle.getnframes()
        rate = handle.getframerate()
    if rate <= 0:
        raise RuntimeError(f"WAV has no sample rate: {path}")
    return frames / float(rate)


def _redact(text: str) -> str:
    secret = os.environ.get("GEMINI_API_KEY", "")
    cleaned = text.replace(secret, "[redacted]") if secret else text
    return cleaned[:500]


def _audio_bytes(data: dict) -> bytes:
    steps = data.get("steps") or []
    for step in steps:
        for block in step.get("content") or []:
            if block.get("type") == "audio" and block.get("data"):
                return base64.b64decode(block["data"])
    output = data.get("output_audio") or {}
    if output.get("data"):
        return base64.b64decode(output["data"])
    raise RuntimeError("TTS response did not include audio")


def _speak(text: str) -> bytes:
    body = json.dumps(
        {
            "model": MODEL,
            "input": [
                {
                    "type": "user_input",
                    "content": [
                        {
                            "type": "text",
                            "text": text,
                            "annotations": [{"type": "speech_metadata", "style": STYLE}],
                        }
                    ],
                }
            ],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": VOICE}]},
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        URL,
        data=body,
        headers={
            "content-type": "application/json",
            "x-goog-api-key": os.environ["GEMINI_API_KEY"],
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
            if response.status != 200:
                raise RuntimeError(f"HTTP {response.status}")
            return _audio_bytes(json.loads(response.read()))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {_redact(detail)}") from exc


def _log(shot_id: str, key: str, started: float, hit: bool, status: str, error: str | None) -> None:
    log_call(
        {
            "ts": datetime.now(timezone.utc).isoformat(),
            "stage": "narration",
            "shot_id": shot_id,
            "provider": "gemini",
            "model": MODEL,
            "params": {"voice": VOICE, "style": STYLE},
            "seed": None,
            "input_hash": key,
            "cache_hit": hit,
            "latency_s": round(time.perf_counter() - started, 3),
            "gpu_minutes": 0,
            "cost_estimate_usd": 0,
            "status": status,
            "error": error,
        }
    )


def _read_meta(path: Path) -> dict | None:
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return None
    return data


def _speak_limited(text: str) -> bytes:
    """Free tier allows 3 TTS requests a minute. Wait out a 429, then try again."""
    last_error: Exception | None = None
    for attempt in range(4):
        try:
            return _speak(text)
        except RuntimeError as exc:
            last_error = exc
            message = str(exc)
            if "429" not in message or attempt == 3 or "per day" in message:
                raise
            time.sleep(35)
    assert last_error is not None
    raise last_error


def speak_shot(shot: dict) -> dict:
    shot_id = shot["id"]
    text = shot["narration"]["text"]
    key = cache_key({"text": text}, MODEL, {"voice": VOICE, "style": STYLE}, None)
    wav_path = NARRATION_DIR / f"{shot_id}.wav"
    meta_path = NARRATION_DIR / f"{shot_id}.json"
    meta = _read_meta(meta_path)
    started = time.perf_counter()
    if cache_is_current(meta, wav_path, key):
        _log(shot_id, key, started, True, "ok", None)
        print(f"narration {shot_id} cache_hit duration_s={meta['duration_s']}")
        return meta
    try:
        audio = _speak_limited(text)
        NARRATION_DIR.mkdir(parents=True, exist_ok=True)
        wav_path.write_bytes(audio)
        duration = round(wav_seconds(wav_path), 3)
        saved = {
            "shot_id": shot_id,
            "duration_s": duration,
            "input_hash": key,
            "model": MODEL,
            "voice": VOICE,
            "style": STYLE,
            "target_s": round(target_seconds(shot["duration_s"], duration), 3),
        }
        meta_path.write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
        _log(shot_id, key, started, False, "ok", None)
        print(
            f"narration {shot_id} status=ok duration_s={duration} "
            f"latency_s={round(time.perf_counter() - started, 3)}"
        )
        elapsed = time.perf_counter() - started
        if elapsed < 21:
            time.sleep(21 - elapsed)
        return saved
    except Exception as exc:
        _log(shot_id, key, started, False, "error", _redact(str(exc)))
        print(f"narration {shot_id} error={_redact(str(exc))}")
        raise


def main() -> None:
    load_dotenv(ROOT / ".env")
    if not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit("missing env: GEMINI_API_KEY")
    storyboard_path = ROOT / "storyboard.json"
    storyboard = load_storyboard(storyboard_path)
    validate_storyboard(storyboard)
    errors = 0
    for shot in storyboard["shots"]:
        try:
            speak_shot(shot)
        except Exception as exc:
            errors += 1
            if "per day" in str(exc):
                break
    if errors:
        raise SystemExit(f"narration failed shots={errors}")
    print(f"narration ok shots={len(storyboard['shots'])}")


if __name__ == "__main__":
    main()
