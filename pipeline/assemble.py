"""Assemble the radio cut or the two picture films."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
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


FONT = Path("C:/Windows/Fonts/arial.ttf")
KEYFRAMES_DIR = ROOT / "outputs" / "keyframes"
SHOTS_DIR = ROOT / "outputs" / "shots"
FILM_9X16 = FINAL_DIR / "film_9x16.mp4"
FILM_16X9 = FINAL_DIR / "film_16x9.mp4"


def _filter_path(path: Path) -> str:
    return path.as_posix().replace(":", r"\:")


def _subtitle_text(text: str) -> str:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if len(trial) <= 40:
            current = trial
            continue
        if current:
            lines.append(current)
        current = word
    if current:
        lines.append(current)
    if len(lines) <= 2:
        return "\n".join(lines)
    midpoint = max(1, len(words) // 2)
    return " ".join(words[:midpoint]) + "\n" + " ".join(words[midpoint:])


def _shot_length(shot: dict, meta: dict) -> float:
    return target_seconds(float(shot["duration_s"]), float(meta["duration_s"]))


def _ken_burns(
    image: Path,
    length: float,
    size: tuple[int, int],
    subtitle_path: Path,
    zoom_in: bool,
    destination: Path,
) -> None:
    width, height = size
    frames = max(1, round(length * 25))
    big_w, big_h = width * 2, height * 2
    start = "1" if zoom_in else "1.10"
    step = "min(zoom+0.0010,1.10)" if zoom_in else "max(zoom-0.0010,1)"
    zoom = f"if(eq(on,0),{start},{step})"
    video = (
        f"scale={big_w}:{big_h}:force_original_aspect_ratio=increase,"
        f"crop={big_w}:{big_h},"
        f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={width}x{height}:fps=25,"
        f"drawtext=fontfile='{_filter_path(FONT)}':textfile='{_filter_path(subtitle_path)}':"
        "fontsize=42:fontcolor=white:borderw=3:bordercolor=black:"
        "x=(w-text_w)/2:y=h-220:line_spacing=10,"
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


def _end_card(length: float, size: tuple[int, int], text: str, destination: Path) -> None:
    width, height = size
    frames = max(1, round(length * 25))
    label = destination.with_suffix(".txt")
    label.write_text(text, encoding="utf-8")
    video = (
        f"drawtext=fontfile='{_filter_path(FONT)}':textfile='{_filter_path(label)}':"
        "fontsize=64:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2,"
        "format=yuv420p"
    )
    _run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c=black:s={width}x{height}:r=25:d={length:.3f}",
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


def _concat(paths: list[Path], listing: Path, destination: Path, audio: bool) -> None:
    listing.write_text("".join(f"file '{path.as_posix()}'\n" for path in paths), encoding="utf-8")
    args = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing)]
    if audio:
        args.extend(["-c:a", "pcm_s16le"])
    else:
        args.extend(["-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast"])
    args.append(str(destination))
    _run(args)


def _build_one_film(storyboard: dict, size: tuple[int, int], destination: Path) -> float:
    if not FONT.is_file():
        raise SystemExit(f"missing font: {FONT}")
    shots = storyboard["shots"]
    card = storyboard["end_card"]
    card_length = float(card["duration_s"])
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        clips: list[Path] = []
        padded: list[Path] = []
        total = 0.0
        if not PLACEHOLDER_PATH.is_file():
            raise SystemExit("missing music: placeholder.wav. Run make music first.")
        for shot in shots:
            source = SHOTS_DIR / f"{shot['id']}.mp4"
            if not source.is_file():
                raise SystemExit(f"missing shot: {source.name}. Run make shots first.")
            meta = _shot_meta(shot["id"])
            length = _shot_length(shot, meta)
            total += length
            subtitle = temp / f"{shot['id']}.txt"
            subtitle.write_text(_subtitle_text(shot["narration"]["subtitle_en"]), encoding="utf-8")
            clip = temp / f"{shot['id']}.mp4"
            _fit_shot(source, length, size, subtitle, clip)
            clips.append(clip)
            audio = temp / f"{shot['id']}.wav"
            _pad_shot(shot, meta, audio)
            padded.append(audio)
            print(f"film {size[0]}x{size[1]} {shot['id']} s={length:.2f}")
        card_clip = temp / "end.mp4"
        _end_card(card_length, size, card["text"], card_clip)
        clips.append(card_clip)
        total += card_length
        picture = temp / "picture.mp4"
        _concat(clips, temp / "video.txt", picture, audio=False)
        voice = temp / "voice.wav"
        _concat(padded, temp / "audio.txt", voice, audio=True)
        voiced = temp / "voiced.wav"
        _run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(voice),
                "-af",
                f"apad=pad_dur={card_length:.3f}",
                "-t",
                f"{total:.3f}",
                str(voiced),
            ]
        )
        FINAL_DIR.mkdir(parents=True, exist_ok=True)
        _run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(picture),
                "-i",
                str(voiced),
                "-i",
                str(PLACEHOLDER_PATH),
                "-filter_complex",
                "[1:a][2:a]amix=inputs=2:duration=first:dropout_transition=0[a]",
                "-map",
                "0:v",
                "-map",
                "[a]",
                "-t",
                f"{total:.3f}",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                str(destination),
            ]
        )
    print(f"film ok path={destination} target_s={round(total, 3)}")
    return total


def _fit_shot(
    source: Path,
    length: float,
    size: tuple[int, int],
    subtitle_path: Path,
    destination: Path,
) -> None:
    width, height = size
    video = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
        f"drawtext=fontfile='{_filter_path(FONT)}':textfile='{_filter_path(subtitle_path)}':"
        "fontsize=42:fontcolor=white:borderw=3:bordercolor=black:"
        "x=(w-text_w)/2:y=h-220:line_spacing=10,"
        "format=yuv420p"
    )
    _run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(source),
            "-vf",
            video,
            "-t",
            f"{length:.3f}",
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


def build_films(storyboard: dict) -> tuple[Path, Path]:
    _require_ffmpeg()
    _build_one_film(storyboard, (1080, 1920), FILM_9X16)
    _build_one_film(storyboard, (1920, 1080), FILM_16X9)
    return FILM_9X16, FILM_16X9


def main() -> None:
    storyboard = load_storyboard(ROOT / "storyboard.json")
    validate_storyboard(storyboard)
    if len(sys.argv) > 1 and sys.argv[1] == "radio":
        build_radio(storyboard)
        return
    build_films(storyboard)


if __name__ == "__main__":
    main()
