"""Checks for keyframe prompts and cache decisions. No model calls."""

import json
from pathlib import Path

from pipeline.common import ROOT, load_storyboard
from pipeline.keyframes import (
    MODEL,
    PARAMS,
    keyframe_key,
    prompt_for,
    still_is_current,
)

STORY = load_storyboard(ROOT / "storyboard.json")
NOTEBOOK = ROOT / "notebooks" / "flux_keyframes.ipynb"


def _shot(shot_id: str) -> dict:
    for shot in STORY["shots"]:
        if shot["id"] == shot_id:
            return shot
    raise AssertionError(shot_id)


def test_s01_prompt_has_the_style_and_no_person() -> None:
    # Given the empty room.
    # When the prompt is built.
    # Then the shared style and the room are both in it, and no character is added.
    text = prompt_for(STORY, _shot("s01"))
    assert STORY["meta"]["style_block"] in text
    assert "No people." in text
    assert "fourteen" not in text


def test_s02_prompt_uses_the_fourteen_year_old() -> None:
    # Given the first cup.
    # When the prompt is built.
    # Then the boy description is included with the picture prompt.
    text = prompt_for(STORY, _shot("s02"))
    assert "boy of fourteen" in text
    assert "fourteen-year-old" in text


def test_no_prompt_points_at_the_previous_shot() -> None:
    # Given every shot.
    # When each prompt is built.
    # Then none of them tell the model to copy the previous picture.
    for shot in STORY["shots"]:
        assert "same as the previous shot" not in prompt_for(STORY, shot).lower()


def test_hash_changes_when_the_seed_changes() -> None:
    # Given one shot.
    # When the seed differs.
    # Then the cache key differs, and a key is 64 hex characters.
    shot = _shot("s01")
    first = keyframe_key(STORY, shot)
    changed = dict(shot)
    changed["seed"] = shot["seed"] + 1
    assert first != keyframe_key(STORY, changed)
    assert len(first) == 64


def test_a_missing_png_is_not_ready() -> None:
    # Given no downloaded still.
    # When the file check runs.
    # Then the shot is not ready.
    assert still_is_current(STORY, _shot("s01"), Path("missing-keyframes")) is False


def test_notebook_matches_this_storyboard_and_the_t4_settings() -> None:
    # Given the Kaggle notebook.
    # When its saved storyboard and settings are read.
    # Then they match the film and the safe T4 settings.
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    sources = []
    for cell in notebook["cells"]:
        source = cell["source"]
        text = "".join(source) if isinstance(source, list) else source
        sources.append(text)
    joined = "\n".join(sources)
    assert MODEL in joined
    assert "torch.float16" in joined
    assert "enable_model_cpu_offload" in joined
    assert "RUN_ALL = False" in joined
    assert str(PARAMS["height"]) in joined
    assert "bfloat16" not in joined
    assert "klein-9B" not in joined
    assert "BAKED_STORYBOARD = " in joined


if __name__ == "__main__":
    test_s01_prompt_has_the_style_and_no_person()
    test_s02_prompt_uses_the_fourteen_year_old()
    test_no_prompt_points_at_the_previous_shot()
    test_hash_changes_when_the_seed_changes()
    test_a_missing_png_is_not_ready()
    test_notebook_matches_this_storyboard_and_the_t4_settings()
    print("keyframe checks ok")
