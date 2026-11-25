"""Check the dummy storyboard against the schema."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline.common import StoryboardError, load_storyboard, validate_storyboard

DUMMY = Path(__file__).resolve().parent / "dummy_storyboard.json"


def main() -> None:
    data = load_storyboard(DUMMY)
    if len(data["shots"]) != 2:
        raise SystemExit("dummy storyboard must have 2 shots")
    validate_storyboard(data)

    broken = copy.deepcopy(data)
    del broken["shots"][0]["narration"]
    try:
        validate_storyboard(broken)
    except StoryboardError as exc:
        text = str(exc)
        if "Invalid storyboard" not in text or "narration" not in text:
            raise SystemExit(f"broken storyboard message was unclear: {text}") from exc
    else:
        raise SystemExit("broken storyboard should fail")

    print("storyboard ok")


if __name__ == "__main__":
    main()
