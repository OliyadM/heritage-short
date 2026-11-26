# Heritage Short

## What it does

Buna is a 10-shot film. One storyboard file feeds six stages: script, narration, keyframes, shots, music, and assemble. The script stage keeps the hand-written storyboard. Narration is Gemini TTS, voice Kore. The stills are the locked png files in outputs/keyframes. Shots are a slow move on each still. Music is a quiet sine tone when no ACE-Step cue is present. Assemble burns the English subtitles, ducks that tone under the voice, adds a 3-second "Made with AI" card, and writes both 1080x1920 and 1920x1080.

## One command

```
make film
```

That validates the storyboard, then runs the six stages in order. A saved narration file or still is reused. The command does not call Gemini again when the wav files match the lines. It does not draw a new still. Put the png files in outputs/keyframes before the first run. FFmpeg must be installed. Copy .env.example to .env and set GEMINI_API_KEY before `make narration` can speak a new line. Keys stay in .env.

This PC has no `make` program. The Makefile is still the entry point. The same order, from the repo folder with the venv Python, is `pipeline.script`, `pipeline.narration`, `pipeline.keyframes`, `pipeline.shots`, `pipeline.music`, then `pipeline.assemble`.

`make radio` builds the black-screen voice cut only.

## What it costs

Gemini TTS and the stills that were drawn on the free tiers cost $0 at list price. The slow-move shots and both films are encoded on this PC, so GPU minutes are 0. The figures are in COSTS.md.
