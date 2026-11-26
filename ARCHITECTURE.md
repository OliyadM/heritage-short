# Architecture

## Stages

The PC speaks and edits. Kaggle draws and moves.

1. Validate storyboard.json.
2. Narration: Gemini TTS on the PC, one wav per shot.
3. Keyframes: FLUX.2 klein 4B in a Kaggle notebook. The PC does not call Cloudflare.
4. Shots: Wan 2.2 in a Kaggle notebook for s02, s09, and s10. A missing clip becomes Ken Burns on the still.
5. Music: ACE-Step in a Kaggle notebook. A cue is generated at about 30 seconds, then trimmed to the act: 18 s, 27 s, and 22 s. A missing cue becomes the quiet placeholder.
6. Assemble: FFmpeg. Both 9:16 and 16:9, subtitles, ducked music, end card.

Wan is planned at 480p so the free T4 hours can cover the priority shots. That choice is not measured yet.

## Contracts

Stages meet only through storyboard.json and files in outputs/. An image prompt stands alone. The keyframe step adds style_block and the descriptions of that shot's characters.

s04, s05, and s06 are three places: the table, the laptop desk, and the doorway. Subjects sit in the depth of the frame so one still can be cropped to 9:16 and 16:9.

## Caching

A narration file is reused when the spoken text, voice, and style are unchanged. A changed line regenerates only that shot.

## Failure handling

A missing keyframe stops that shot. No picture is invented. A missing Wan clip uses Ken Burns and the fallback is logged. A missing music file uses the placeholder and the fallback is logged. This Cloudflare account is not called again.
