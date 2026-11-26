# Architecture

## Stages

One command, `make film`, runs the stages in this order. Each stage reads storyboard.json and validates it before it does anything else.

1. Script. pipeline/script.py. The storyboard text is hand-written. This stage does not call a model.
2. Narration. pipeline/narration.py. Gemini TTS, model gemini-3.8-flash-tts, voice Kore, style calm. One wav and one duration file per shot. A 429 from the per-minute cap waits 35 seconds. A daily cap stops the run.
3. Keyframes. pipeline/keyframes.py. It checks outputs/keyframes/<shot>.png and the sidecar hash. It does not call a model. The locked stills were drawn on Cloudflare FLUX.2 klein 4B, except s03, which is the earlier Hugging Face still. A missing png stops the run.
4. Shots. pipeline/shots.py. Each still becomes a Ken Burns mp4 in outputs/shots/. The Wan trial for s02 is parked in outputs/shots/wan/ and is not an input.
5. Music. pipeline/music.py. A full set of outputs/music/<cue>.wav files would be used. They are not present. The stage writes outputs/music/placeholder.wav, a 196 Hz sine at low volume, for the length of the film including the end card.
6. Assemble. pipeline/assemble.py. It fits each shot to 1080x1920 and to 1920x1080, burns the English subtitle, mixes the voice with the tone, and appends the 3-second card. The files are outputs/final/film_9x16.mp4 and outputs/final/film_16x9.mp4. `make radio` still writes the black-screen cut.

## Contracts

Stages meet only through storyboard.json and files in outputs/. The picture prompt does not contain the spoken line. The shot length is the storyboard duration, or the spoken length plus 0.8 seconds when the voice is longer.

## Caching

A cache key is the hash of the stage inputs, the model, the parameters, and the seed. Narration reuses a wav when the line, voice, and style are unchanged. A keyframe is ready when the png exists and the sidecar hash matches the current storyboard. A shot clip is reused when that hash and the duration are unchanged. One changed shot does not rebuild the other shots.

## Failure handling

common.py retries a raised call on short waits, and stops after 3 attempts. Narration uses a longer wait for the speech per-minute cap and stops on the daily cap. A missing still or a missing wav stops that stage. No picture and no voice line is invented. A missing Wan clip is not an error: the shot stage writes Ken Burns and logs that provider. A missing ACE-Step cue is not an error: the music stage writes the sine tone and logs provider placeholder.
