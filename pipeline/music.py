"""Quiet placeholder score. ACE-Step files are used when they exist."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from pipeline.assemble import PLACEHOLDER_PATH, _placeholder, _sample_rate
from pipeline.common import ROOT, cache_key, load_storyboard, log_call, validate_storyboard
from pipeline.narration import NARRATION_DIR, target_seconds

MUSIC_DIR = ROOT / "outputs" / "music"


def _film_seconds(storyboard: dict) -> float:
    total = float(storyboard["end_card"]["duration_s"])
    for shot in storyboard["shots"]:
        meta_path = NARRATION_DIR / f"{shot['id']}.json"
        if not meta_path.is_file():
            raise SystemExit(f"missing narration duration: {meta_path.name}")
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        total += target_seconds(float(shot["duration_s"]), float(meta["duration_s"]))
    return total


def _cue_ready(cue_id: str) -> Path | None:
    path = MUSIC_DIR / f"{cue_id}.wav"
    if path.is_file() and path.stat().st_size > 0:
        return path
    return None


def main() -> None:
    storyboard = load_storyboard(ROOT / "storyboard.json")
    validate_storyboard(storyboard)
    cues = storyboard["music_cues"]
    ready = [path for cue in cues if (path := _cue_ready(cue["id"]))]
    duration = round(_film_seconds(storyboard), 3)
    key = cache_key({"cues": [cue["id"] for cue in cues], "duration_s": duration}, "placeholder", {"hz": 196}, None)
    if len(ready) == len(cues):
        provider = "acestep"
        model = "ACE-Step"
        status_path = ready[0]
    else:
        voice = NARRATION_DIR / "s01.wav"
        if not voice.is_file():
            raise SystemExit("missing narration audio: s01.wav")
        _placeholder(duration, _sample_rate(voice))
        provider = "placeholder"
        model = "sine-196hz"
        status_path = PLACEHOLDER_PATH
    log_call(
        {
            "ts": datetime.now(timezone.utc).isoformat(),
            "stage": "music",
            "shot_id": "score",
            "provider": provider,
            "model": model,
            "params": {"duration_s": duration, "volume": 0.04},
            "seed": cues[0]["seed"] if cues else None,
            "input_hash": key,
            "cache_hit": provider == "acestep",
            "latency_s": 0,
            "gpu_minutes": 0,
            "cost_estimate_usd": 0,
            "status": "ok",
            "error": None,
        }
    )
    print(f"music ok provider={provider} path={status_path.name} duration_s={duration}")


if __name__ == "__main__":
    main()
