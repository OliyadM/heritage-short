"""Checks for narration timing and cache decisions. No model calls."""

from pathlib import Path

from pipeline.narration import cache_is_current, target_seconds


def test_target_keeps_the_storyboard_length() -> None:
    # Given a shot whose voice is shorter than the storyboard.
    # When the target length is chosen.
    # Then the storyboard length remains.
    assert target_seconds(7, 3.2) == 7


def test_target_grows_when_the_voice_is_longer() -> None:
    # Given a voice that runs past the storyboard length.
    # When the target length is chosen.
    # Then the voice plus a short tail is used.
    assert target_seconds(5, 6.4) == 7.2


def test_cache_requires_the_same_hash_and_a_file() -> None:
    # Given a saved hash and a missing wav.
    # When the cache is checked.
    # Then it is not a hit.
    missing = Path("missing-narration.wav")
    assert cache_is_current({"input_hash": "abc"}, missing, "abc") is False
    assert cache_is_current({"input_hash": "old"}, Path(__file__), "abc") is False
    assert cache_is_current({"input_hash": "abc"}, Path(__file__), "abc") is True


if __name__ == "__main__":
    test_target_keeps_the_storyboard_length()
    test_target_grows_when_the_voice_is_longer()
    test_cache_requires_the_same_hash_and_a_file()
    print("narration checks ok")
