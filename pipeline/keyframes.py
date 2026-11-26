"""Check keyframe stills. The pictures are drawn on Kaggle, not on this PC.

notebooks/flux_keyframes.ipynb draws them. Copy that folder into outputs/keyframes.
A missing still stops the stage. This module never invents a picture.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from pipeline.common import (
    OUTPUTS,
    ROOT,
    StoryboardError,
    cache_key,
    load_storyboard,
    log_call,
    validate_storyboard,
)

MODEL = "black-forest-labs/FLUX.2-klein-4B"
PARAMS = {
    "height": 512,
    "width": 512,
    "num_inference_steps": 4,
    "guidance_scale": 1.0,
    "dtype": "float16",
}
KEYFRAMES_DIR = OUTPUTS / "keyframes"
FORBIDDEN = "same as the previous shot"


def character_lines(story: dict, shot: dict) -> list[str]:
    """Descriptions for this shot only, in character_ids order."""
    by_id = {item["id"]: item["description"].strip() for item in story["characters"]}
    lines = []
    for character_id in shot["character_ids"]:
        if character_id not in by_id:
            raise StoryboardError(f"{shot['id']} names an unknown character: {character_id}")
        lines.append(by_id[character_id])
    return lines


def prompt_for(story: dict, shot: dict) -> str:
    """style_block, then this shot's characters, then its own image prompt."""
    parts = [story["meta"]["style_block"].strip(), *character_lines(story, shot)]
    image_prompt = shot["image_prompt"].strip()
    if not image_prompt:
        raise StoryboardError(f"{shot['id']} has an empty image_prompt")
    parts.append(image_prompt)
    text = "\n\n".join(parts)
    if FORBIDDEN in text.lower():
        raise StoryboardError(f"{shot['id']} prompt refers to the previous shot")
    return text


def keyframe_fields(story: dict, shot: dict) -> dict:
    return {
        "style_block": story["meta"]["style_block"].strip(),
        "characters": character_lines(story, shot),
        "image_prompt": shot["image_prompt"].strip(),
    }


def keyframe_key(story: dict, shot: dict) -> str:
    return cache_key(keyframe_fields(story, shot), MODEL, PARAMS, shot["seed"])


def _read_json(path: Path) -> dict | None:
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return None
    return data


def still_is_current(story: dict, shot: dict, directory: Path = KEYFRAMES_DIR) -> bool:
    """True when the png exists and its sidecar hash matches this storyboard."""
    shot_id = shot["id"]
    png = directory / f"{shot_id}.png"
    meta = _read_json(directory / f"{shot_id}.json")
    if not png.is_file() or png.stat().st_size <= 0 or not meta:
        return False
    return meta.get("input_hash") == keyframe_key(story, shot) and meta.get("shot_id") == shot_id


def _log(
    shot_id: str,
    key: str,
    seed: int,
    hit: bool,
    status: str,
    error: str | None,
    provider: str,
) -> None:
    log_call(
        {
            "ts": datetime.now(timezone.utc).isoformat(),
            "stage": "keyframes",
            "shot_id": shot_id,
            "provider": provider,
            "model": MODEL,
            "params": PARAMS,
            "seed": seed,
            "input_hash": key,
            "cache_hit": hit,
            "latency_s": 0,
            "gpu_minutes": 0,
            "cost_estimate_usd": 0,
            "status": status,
            "error": error,
        }
    )


def main() -> None:
    storyboard_path = ROOT / "storyboard.json"
    storyboard = load_storyboard(storyboard_path)
    validate_storyboard(storyboard)
    missing = []
    for shot in storyboard["shots"]:
        key = keyframe_key(storyboard, shot)
        if still_is_current(storyboard, shot):
            meta = _read_json(KEYFRAMES_DIR / f"{shot['id']}.json") or {}
            _log(shot["id"], key, shot["seed"], True, "ok", None, str(meta.get("provider") or "cached"))
            print(f"keyframe {shot['id']} ready")
            continue
        missing.append(shot["id"])
        _log(shot["id"], key, shot["seed"], False, "error", "missing keyframe", "none")
        print(f"keyframe {shot['id']} missing")
    if missing:
        joined = ", ".join(missing)
        raise SystemExit(
            "Missing stills: "
            f"{joined}. This stage does not call a model. "
            "Put each png and sidecar in outputs/keyframes, then run this again."
        )
    print(f"keyframes ok shots={len(storyboard['shots'])}")


if __name__ == "__main__":
    main()
