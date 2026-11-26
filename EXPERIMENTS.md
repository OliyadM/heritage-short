# Experiments

One change is recorded per entry. Seeds below are the smoke-test seeds, not the film seeds in storyboard.json.

## How to log an experiment

Write the date, the one thing that changed, the fixed seed, and the result. A kept change also gets a line in runs.jsonl when a model was called.

## 2026-11-26 Gemini speech smoke

- Change: one call, model gemini-3.8-flash-tts, voice Kore, text "This is a smoke test.", style calm.
- Result: HTTP 200. 109948 bytes of WAV. Latency 4.834 s. File: outputs/smoke/speech.wav.
- Kept: this is the narration provider.

## 2026-11-26 Gemini text smoke

- Change: one call, model gemini-3.8-flash, prompt "Reply with the single word ready."
- Result: HTTP 503, "This model is currently experiencing high demand."
- Retry the same day: gemini-3.8-flash, gemini-3.5-flash, and gemini-flash-latest all returned HTTP 503. gemini-2.5-flash returned HTTP 404 and told new users to use gemini-3.8-flash. gemini-3.1-flash-lite returned HTTP 200.
- Kept: the key is valid. The film narration uses the speech model, which already returned 200. script.py stays optional and can use gemini-3.1-flash-lite while 3.8-flash is busy.

## 2026-11-26 Cloudflare request shapes

- Change: same account id 79b8d6bfa680964bfa124f3a41598763. Compared the documented text call, the same call with header cf-aig-gateway-id: default, the JSON envelope form, and the FLUX.2 klein 4B multipart call with and without that header.
- Token checks: user tokens (cfut_) returned HTTP 200 from GET /user/tokens/verify. Permissions on the create form were Account / Workers AI / Read and Account / Workers AI / Edit, include this account, no IP filter.
- Result: every Workers AI call returned HTTP 401, code 10000, Authentication error. A later account token (cfat_) failed earlier, at verify, with code 1000, Invalid API Token.
- Not kept: Cloudflare is not the stills provider. See FAILURES.md and DECISIONS.md.

## 2026-11-26 Where the stills run

- Change: hosted Hugging Face inference was checked against Hugging Face's pricing page and a staff forum reply from 8 Oct 2026. Free accounts have no included inference credits.
- Result: stills move to a Kaggle notebook running the Apache 2.0 weights of black-forest-labs/FLUX.2-klein-4B. This notebook has not been run yet. No picture exists.

## 2026-11-26 Narration of Buna

- Change: speak storyboard.json with gemini-3.8-flash-tts, voice Kore, style calm. One file per shot. Seed is the storyboard text, not a number.
- Result: 10 WAV files in outputs/narration/. Spoken lengths: s01 2.48, s02 4.25, s03 2.80, s04 5.65, s05 2.65, s06 3.16, s07 4.46, s08 7.44, s09 5.40, s10 4.91 seconds. s08 is longer than its 7 s storyboard value, so that shot becomes 8.24 s. The radio cut is 68.24 s.
- Cache: the next run logged a cache hit for every shot and made no new model call.
- Kept: this voice and style for the radio-cut test. Do not pad the words before the test.

## 2026-11-26 Radio cut heard, storyboard v2 written, not spoken

- Change: after hearing the 84-word cut, the storyboard text, subtitles, and s04-s06 pictures were rewritten into one continuous voice. The spoken proverb "everything changes" came out. s05's age in the picture prompt was set back to twenty-five so it matches the locked ages. No model was called.
- Result: storyboard.json validates, 0 schema errors, 10 shots, 67 s on the clock, 192 words. Text and subtitle match on every shot. At the measured v1 pace of about 1.9 words a second, the voice alone would be about 99 s, and the cut would pass 90 s.
- Not kept as a run: do not call the speech model on v2 until the lines are shorter or a cut over 90 s is accepted. Several subtitles are over 80 characters, so the later burn-in will need a split. That does not block the storyboard.

## 2026-11-26 v2 to v3, words shortened, not spoken

- Hypothesis: if the continuous voice is kept and only extra phrases are removed, the line count can fall to 115–130 words and the cut can stay inside 90 seconds.
- Change: narration text and the matching subtitle on all 10 shots. No picture prompt, shot, or seed was changed. No model was called.
- Result: 129 words. At the measured pace of about 1.9 words a second, the voice is about 68 seconds, inside the 67-second shot clock with only a small overrun on the longer lines.
- Decision: wait. Show the lines before any Gemini TTS call.

## 2026-11-26 Ages made culturally realistic, not spoken

- Change: the boy is fourteen, not a toddler. The daughter is twelve, not four. The man is 18, 25, 32, then 42. s02 now says "At fourteen." Matching picture prompts were changed. No model was called.
- Result: storyboard.json validates, 0 schema errors. Narration is 127 words. Text and subtitle still match on every shot.
- Decision: show the lines before any Gemini TTS call.

## 2026-11-26 v3 speech started, daily cap stopped it

- Change: the accepted 127-word lines were sent to Gemini TTS, voice Kore, style calm. No picture prompt was changed.
- Result: s01 is 4.19 s, s08 is 7.22 s, s09 is 5.28 s, and s10 is 7.83 s. Those four match the current lines. s02 through s07 returned HTTP 429, 10 requests per day, retry in about 18 hours. The radio file was not rebuilt.
- Decision: speak only the six missing shots after the cap resets, then rebuild the radio cut.

## 2026-11-26 v3 voice completed and radio cut rebuilt

- Change: one smoke line on a second free Gemini account, then s02 through s07. s01 and s08 through s10 were already current, so they were not spoken again. The radio cut was rebuilt from all ten.
- Result: spoken lengths are s01 4.19 s, s02 5.80 s, s03 4.61 s, s04 6.62 s, s05 7.52 s, s06 5.13 s, s07 5.25 s, s08 7.22 s, s09 5.28 s, s10 7.83 s. outputs/final/radio_9x16.mp4 is 71.96 s. Video and audio match. s05, s08, and s10 ran past their storyboard lengths.
- Decision: keep this cut. The author listens before any picture run.
