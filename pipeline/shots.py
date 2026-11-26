"""One moving clip per shot. Ken Burns is the fallback. A Wan trial is not used."""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from pipeline.assemble import _require_ffmpeg, _run, _tool
from pipeline.common import OUTPUTS, ROOT, cache_key, load_storyboard, log_call, validate_storyboard
from pipeline.keyframes import KEYFRAMES_DIR, keyframe_key
from pipeline.narration import target_seconds

SHOTS_DIR = OUTPUTS / "shots"
WAN_DIR = SHOTS_DIR / "wan"
MODEL = "ken_burns"
PARAMS = {"width": 1080, "height": 1080, "fps": 25}


def _meta_path(shot_id: str) -> Path:
    return SHOTS_DIR / f"{shot_id}.json"


def _clip_path(shot_id: str) -> Path:
    return SHOTS_DIR / f"{shot_id}.mp4"


def _read_meta(shot_id: str) -> dict | None:
    path = _meta_path(shot_id)
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return None
    return data


def _park_wan_trial() -> None:
    """The s02 Wan clip is a square trial. It is not the shot the film uses."""
    clip = _clip_path("s02")
    if not clip.is_file():
        return
    meta = _read_meta("s02")
    if meta and meta.get("provider") == "ken_burns":
        return
    probe = subprocess.run(
        [
            _tool("ffprobe"),
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width",
            "-of",
            "csv=p=0",
            str(clip),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    width = probe.stdout.strip()
    if width != "640":
        return
    WAN_DIR.mkdir(parents=True, exist_ok=True)
    destination = WAN_DIR / "s02.mp4"
    if destination.exists():
        destination.unlink()
    clip.replace(destination)
    print(f"shots parked wan trial path={destination}")


def _ken_burns(image: Path, length: float, zoom_in: bool, destination: Path) -> None:
    frames = max(1, round(length * PARAMS["fps"]))
    side = PARAMS["width"]
    big = side * 2
    start = "1" if zoom_in else "1.10"
    step = "min(zoom+0.0010,1.10)" if zoom_in else "max(zoom-0.0010,1)"
    zoom = f"if(eq(on,0),{start},{step})"
    video = (
        f"scale={big}:{big}:force_original_aspect_ratio=increase,crop={big}:{big},"
        f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={side}x{side}:fps=25,"
        "format=yuv420p"
    )
    _run(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-i",
            str(image),
            "-vf",
            video,
            "-frames:v",
            str(frames),
            "-r",
            "25",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            str(destination),
        ]
    )


def _log(shot_id: str, key: str, seed: int, hit: bool, provider: str) -> None:
    log_call(
        {
            "ts": datetime.now(timezone.utc).isoformat(),
            "stage": "shots",
            "shot_id": shot_id,
            "provider": provider,
            "model": MODEL if provider == "ken_burns" else "wan2.2",
            "params": PARAMS,
            "seed": seed,
            "input_hash": key,
            "cache_hit": hit,
            "latency_s": 0,
            "gpu_minutes": 0,
            "cost_estimate_usd": 0,
            "status": "ok",
            "error": None,
        }
    )


def build_shot(storyboard: dict, shot: dict, index: int) -> None:
    meta_path = ROOT / "outputs" / "narration" / f"{shot['id']}.json"
    spoken = json.loads(meta_path.read_text(encoding="utf-8"))
    length = target_seconds(float(shot["duration_s"]), float(spoken["duration_s"]))
    key = cache_key(
        {"keyframe": keyframe_key(storyboard, shot), "duration_s": round(length, 3)},
        MODEL,
        PARAMS,
        shot["seed"],
    )
    clip = _clip_path(shot["id"])
    saved = _read_meta(shot["id"])
    if saved and saved.get("input_hash") == key and clip.is_file() and clip.stat().st_size > 0:
        _log(shot["id"], key, shot["seed"], True, "ken_burns")
        print(f"shots {shot['id']} cache_hit")
        return
    image = KEYFRAMES_DIR / f"{shot['id']}.png"
    if not image.is_file():
        raise SystemExit(f"missing still: {image.name}")
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    _ken_burns(image, length, index % 2 == 0, clip)
    saved = {
        "shot_id": shot["id"],
        "input_hash": key,
        "provider": "ken_burns",
        "model": MODEL,
        "seed": shot["seed"],
        "duration_s": round(length, 3),
        "fallback": shot["fallback"],
    }
    _meta_path(shot["id"]).write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
    _log(shot["id"], key, shot["seed"], False, "ken_burns")
    print(f"shots {shot['id']} provider=ken_burns s={length:.2f}")


def main() -> None:
    _require_ffmpeg()
    storyboard = load_storyboard(ROOT / "storyboard.json")
    validate_storyboard(storyboard)
    _park_wan_trial()
    for index, shot in enumerate(storyboard["shots"]):
        build_shot(storyboard, shot, index)
    print(f"shots ok shots={len(storyboard['shots'])}")


if __name__ == "__main__":
    main()
