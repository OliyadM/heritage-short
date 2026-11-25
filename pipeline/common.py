"""Load and check a storyboard, cache stage outputs, retry calls, and log them."""

from __future__ import annotations

import hashlib
import json
import tempfile
import time
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schema" / "storyboard.schema.json"
RUNS_PATH = ROOT / "runs.jsonl"
OUTPUTS = ROOT / "outputs"

LOG_FIELDS = (
    "ts",
    "stage",
    "shot_id",
    "provider",
    "model",
    "params",
    "seed",
    "input_hash",
    "cache_hit",
    "latency_s",
    "gpu_minutes",
    "cost_estimate_usd",
    "status",
    "error",
)

DEFAULT_WAITS = (1, 2, 4)


class StoryboardError(Exception):
    """The storyboard or its schema cannot be used."""


def load_storyboard(path: str | Path) -> dict:
    file_path = Path(path)
    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise StoryboardError(f"Storyboard not found: {file_path}") from exc
    except json.JSONDecodeError as exc:
        raise StoryboardError(f"Storyboard is not valid JSON: {file_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise StoryboardError("Storyboard must be a JSON object")
    return data


def validate_storyboard(data: dict, schema_path: Path = SCHEMA_PATH) -> None:
    if not schema_path.is_file():
        raise StoryboardError(
            f"Schema not found: {schema_path}. The schema is added in step 2."
        )
    try:
        import jsonschema
    except ImportError as exc:
        raise StoryboardError("jsonschema is not installed. Run make setup.") from exc
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as exc:
        raise StoryboardError(f"Invalid storyboard: {exc.message}") from exc


def cache_key(fields: Any, model: str, params: Any, seed: Any) -> str:
    payload = {
        "fields": fields,
        "model": model,
        "params": params,
        "seed": seed,
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def cache_file(stage: str, key: str, suffix: str) -> Path:
    safe_stage = stage.strip().replace("\\", "/").split("/")[-1]
    if not safe_stage or safe_stage in {".", ".."}:
        raise ValueError(f"Invalid stage: {stage}")
    extension = suffix if suffix.startswith(".") else f".{suffix}"
    return OUTPUTS / safe_stage / f"{key}{extension}"


def cache_hit(path: Path) -> bool:
    return path.is_file() and path.stat().st_size > 0


def retry(
    fn: Callable[[], Any],
    attempts: int = 3,
    waits: tuple[float, ...] = DEFAULT_WAITS,
) -> Any:
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            return fn()
        except Exception as exc:
            last_error = exc
            if attempt < attempts - 1:
                delay = waits[attempt] if attempt < len(waits) else waits[-1]
                time.sleep(delay)
    assert last_error is not None
    raise last_error


def log_call(record: dict, path: Path = RUNS_PATH) -> None:
    missing = [field for field in LOG_FIELDS if field not in record]
    if missing:
        raise ValueError(f"log line is missing fields: {', '.join(missing)}")
    line = {field: record[field] for field in LOG_FIELDS}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(line, sort_keys=True, default=str) + "\n")


def _self_check() -> None:
    first = cache_key({"b": 1, "a": 2}, "model", {"steps": 4}, 1)
    same = cache_key({"a": 2, "b": 1}, "model", {"steps": 4}, 1)
    changed = cache_key({"a": 2, "b": 1}, "model", {"steps": 4}, 2)
    if first != same or first == changed or len(first) != 64:
        raise SystemExit("hash check failed")

    cached = cache_file("keyframes", first, ".png")
    if cached != OUTPUTS / "keyframes" / f"{first}.png":
        raise SystemExit("cache path check failed")

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        present = root / "cached.png"
        present.write_bytes(b"png")
        if not cache_hit(present) or cache_hit(root / "missing.png"):
            raise SystemExit("cache hit check failed")

        calls = {"n": 0}

        def flaky() -> str:
            calls["n"] += 1
            if calls["n"] < 3:
                raise RuntimeError("fail")
            return "ok"

        if retry(flaky, attempts=3, waits=(0, 0, 0)) != "ok" or calls["n"] != 3:
            raise SystemExit("retry check failed")

        def always_fail() -> None:
            raise RuntimeError("nope")

        try:
            retry(always_fail, attempts=3, waits=(0, 0, 0))
        except RuntimeError:
            pass
        else:
            raise SystemExit("retry should raise after 3 attempts")

        log_path = root / "runs.jsonl"
        record = {field: None for field in LOG_FIELDS}
        record.update(
            {
                "stage": "check",
                "shot_id": "s1",
                "provider": "none",
                "model": "none",
                "params": {},
                "seed": 1,
                "input_hash": first,
                "cache_hit": False,
                "latency_s": 0,
                "gpu_minutes": 0,
                "cost_estimate_usd": 0,
                "status": "ok",
            }
        )
        log_call(record, path=log_path)
        logged = json.loads(log_path.read_text(encoding="utf-8").strip())
        if set(logged) != set(LOG_FIELDS):
            raise SystemExit("log fields check failed")
        try:
            log_call({"stage": "check"}, path=log_path)
        except ValueError:
            pass
        else:
            raise SystemExit("missing log field should fail")

    try:
        validate_storyboard({}, schema_path=ROOT / "schema" / "missing.schema.json")
    except StoryboardError as exc:
        if "Schema not found" not in str(exc):
            raise SystemExit(f"schema error text was unexpected: {exc}") from exc
    else:
        raise SystemExit("missing schema should fail")

    print("validate ok")


if __name__ == "__main__":
    _self_check()
