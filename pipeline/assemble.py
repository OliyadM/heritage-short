"""Radio cut: black picture, narration, and a quiet placeholder tone."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from pipeline.common import ROOT, load_storyboard, validate_storyboard
from pipeline.narration import target_seconds, wav_seconds

NARRATION_DIR = ROOT / "outputs" / "narration"
MUSIC_DIR = ROOT / "outputs" / "music"
FINAL_DIR = ROOT / "outputs" / "final"
RADIO_PATH = FINAL_DIR / "radio_9x16.mp4"
PLACEHOLDER_PATH = MUSIC_DIR / "placeholder.wav"


def _run(args: list[str]) -> None:
    if args and args[0] in {"ffmpeg", "ffprobe"}:
        args = [_tool(args[0]), *args[1:]]
    completed = subprocess.run(args, capture_output=True, text=True)
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "").strip()
        raise RuntimeError(detail[-500:] or f"ffmpeg failed: {args[0]}")


def _tool(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    packages = Path.home() / "AppData" / "Local" / "Microsoft" / "WinGet" / "Packages"
    matches = sorted(packages.glob(f"Gyan.FFmpeg*/ffmpeg-*/bin/{name}.exe"))
    if matches:
        return str(matches[-1])
    raise SystemExit(f"{name} must be on PATH")


def _require_ffmpeg() -> None:
    _tool("ffmpeg")
    _tool("ffprobe")


def _shot_meta(shot_id: str) -> dict:
    path = NARRATION_DIR / f"{shot_id}.json"
    if not path.is_file():
        raise SystemExit(f"missing narration duration: {path.name}. Run make narration first.")
    data = json.loads(path.read_text(encoding="utf-8"))
    wav_path = NARRATION_DIR / f"{shot_id}.wav"
    if not wav_path.is_file() or wav_path.stat().st_size == 0:
        raise SystemExit(f"missing narration audio: {wav_path.name}")
    return data


def _pad_shot(shot: dict, meta: dict, destination: Path) -> float:
    spoken = float(meta["duration_s"])
    length = target_seconds(float(shot["duration_s"]), spoken)
    extra = max(0.0, length - spoken)
    source = NARRATION_DIR / f"{shot['id']}.wav"
    _run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(source),
            "-af",
            f"apad=pad_dur={extra:.3f}",
            "-t",
            f"{length:.3f}",
            str(destination),
        ]
    )
    return length


def _placeholder(duration: float, sample_rate: int) -> None:
    MUSIC_DIR.mkdir(parents=True, exist_ok=True)
    _run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency=196:sample_rate={sample_rate}:duration={duration:.3f}",
            "-af",
            "volume=0.04",
            str(PLACEHOLDER_PATH),
        ]
    )


def _sample_rate(path: Path) -> int:
    completed = subprocess.run(
        [
            _tool("ffprobe"),
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=sample_rate",
            "-of",
            "csv=p=0",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    text = completed.stdout.strip()
    if completed.returncode != 0 or not text.isdigit():
        raise RuntimeError(f"could not read sample rate: {path.name}")
    return int(text)


def build_radio(storyboard: dict) -> Path:
    _require_ffmpeg()
    shots = storyboard["shots"]
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        padded: list[Path] = []
        total = 0.0
        for shot in shots:
            meta = _shot_meta(shot["id"])
            destination = temp / f"{shot['id']}.wav"
            total += _pad_shot(shot, meta, destination)
            padded.append(destination)
        voice = temp / "voice.wav"
        listing = temp / "list.txt"
        listing.write_text(
            "".join(f"file '{path.as_posix()}'\n" for path in padded),
            encoding="utf-8",
        )
        _run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(listing),
                "-c:a",
                "pcm_s16le",
                str(voice),
            ]
        )
        _placeholder(total, _sample_rate(voice))
        mixed = temp / "mixed.wav"
        _run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(voice),
                "-i",
                str(PLACEHOLDER_PATH),
                "-filter_complex",
                "[0:a][1:a]amix=inputs=2:duration=first:dropout_transition=0",
                str(mixed),
            ]
        )
        FINAL_DIR.mkdir(parents=True, exist_ok=True)
        _run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "lavfi",
                "-i",
                f"color=c=black:s=1080x1920:r=25:d={total:.3f}",
                "-i",
                str(mixed),
                "-t",
                f"{total:.3f}",
                "-shortest",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                str(RADIO_PATH),
            ]
        )
    spoken = wav_seconds(NARRATION_DIR / f"{shots[0]['id']}.wav")
    if spoken <= 0:
        raise RuntimeError("first narration file has no audio")
    print(f"radio ok path={RADIO_PATH} target_s={round(total, 3)}")
    return RADIO_PATH


def main() -> None:
    storyboard = load_storyboard(ROOT / "storyboard.json")
    validate_storyboard(storyboard)
    build_radio(storyboard)


if __name__ == "__main__":
    main()
