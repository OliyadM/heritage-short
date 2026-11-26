"""Hand-written storyboard stage. This file does not call a model."""

from __future__ import annotations

from datetime import datetime, timezone

from pipeline.common import ROOT, cache_key, load_storyboard, log_call, validate_storyboard


def main() -> None:
    storyboard = load_storyboard(ROOT / "storyboard.json")
    validate_storyboard(storyboard)
    fields = {
        "title": storyboard["meta"]["title"],
        "shots": [shot["narration"]["text"] for shot in storyboard["shots"]],
    }
    key = cache_key(fields, "hand-written", {}, None)
    log_call(
        {
            "ts": datetime.now(timezone.utc).isoformat(),
            "stage": "script",
            "shot_id": "storyboard",
            "provider": "hand-written",
            "model": "none",
            "params": {},
            "seed": None,
            "input_hash": key,
            "cache_hit": True,
            "latency_s": 0,
            "gpu_minutes": 0,
            "cost_estimate_usd": 0,
            "status": "ok",
            "error": None,
        }
    )
    print(f"script ok shots={len(storyboard['shots'])}")


if __name__ == "__main__":
    main()
