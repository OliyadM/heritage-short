# Experiments

One change is recorded per entry. Seeds below are the smoke-test seeds, not the film seeds in storyboard.json.

## How to log an experiment

Each entry has a hypothesis, one change, the result, and the reason it was kept or dropped. Where a model was called, name the seed and the measured difference. A kept model call also gets a line in runs.jsonl.

An early entry says Cloudflare was not kept. Later entries replace that. The locked stills are the later files.

## 2026-11-26 Gemini speech smoke

- Hypothesis: A calm standard voice can speak one short line on the free tier.
- Reason: Keep Kore on gemini-3.8-flash-tts. The file is 109948 bytes at 4.834 s.
- Change: one call, model gemini-3.8-flash-tts, voice Kore, text "This is a smoke test.", style calm.
- Result: HTTP 200. 109948 bytes of WAV. Latency 4.834 s. File: outputs/smoke/speech.wav.
- Kept: this is the narration provider.

## 2026-11-26 Gemini text smoke

- Hypothesis: gemini-3.8-flash can answer a one-word prompt on this key.
- Reason: The speech model already worked. The text model is not required for the film.
- Change: one call, model gemini-3.8-flash, prompt "Reply with the single word ready."
- Result: HTTP 503, "This model is currently experiencing high demand."
- Retry the same day: gemini-3.8-flash, gemini-3.5-flash, and gemini-flash-latest all returned HTTP 503. gemini-2.5-flash returned HTTP 404 and told new users to use gemini-3.8-flash. gemini-3.1-flash-lite returned HTTP 200.
- Kept: the key is valid. The film narration uses the speech model, which already returned 200. script.py stays optional and can use gemini-3.1-flash-lite while 3.8-flash is busy.

## 2026-11-26 Cloudflare request shapes

- Hypothesis: The documented Workers AI calls succeed on this first account.
- Reason: They did not. That account is not the stills provider. A later account is.
- Change: same account id 79b8d6bfa680964bfa124f3a41598763. Compared the documented text call, the same call with header cf-aig-gateway-id: default, the JSON envelope form, and the FLUX.2 klein 4B multipart call with and without that header.
- Token checks: user tokens (cfut_) returned HTTP 200 from GET /user/tokens/verify. Permissions on the create form were Account / Workers AI / Read and Account / Workers AI / Edit, include this account, no IP filter.
- Result: every Workers AI call returned HTTP 401, code 10000, Authentication error. A later account token (cfat_) failed earlier, at verify, with code 1000, Invalid API Token.
- Not kept: Cloudflare is not the stills provider. See FAILURES.md and DECISIONS.md.

## 2026-11-26 Where the stills run

- Hypothesis: A free Hugging Face inference account includes enough credit to draw a still.
- Reason: It includes none. The Kaggle notebook was the plan at that moment and was not run.
- Change: hosted Hugging Face inference was checked against Hugging Face's pricing page and a staff forum reply from 8 Oct 2026. Free accounts have no included inference credits.
- Result: stills move to a Kaggle notebook running the Apache 2.0 weights of black-forest-labs/FLUX.2-klein-4B. This notebook has not been run yet. No picture exists.

## 2026-11-26 Narration of Buna

- Hypothesis: Ten shots can be spoken and cached, and only a changed line will be spoken again.
- Reason: Keep the voice. The next run was a cache hit and made no new call.
- Change: speak storyboard.json with gemini-3.8-flash-tts, voice Kore, style calm. One file per shot. Seed is the storyboard text, not a number.
- Result: 10 WAV files in outputs/narration/. Spoken lengths: s01 2.48, s02 4.25, s03 2.80, s04 5.65, s05 2.65, s06 3.16, s07 4.46, s08 7.44, s09 5.40, s10 4.91 seconds. s08 is longer than its 7 s storyboard value, so that shot becomes 8.24 s. The radio cut is 68.24 s.
- Cache: the next run logged a cache hit for every shot and made no new model call.
- Kept: this voice and style for the radio-cut test. Do not pad the words before the test.

## 2026-11-26 Radio cut heard, storyboard v2 written, not spoken

- Hypothesis: One continuous voice is clearer than the 84-word cut.
- Reason: Do not speak v2. At the measured pace it would pass 90 seconds.
- Change: after hearing the 84-word cut, the storyboard text, subtitles, and s04-s06 pictures were rewritten into one continuous voice. The spoken proverb "everything changes" came out. s05's age in the picture prompt was set back to twenty-five so it matches the locked ages. No model was called.
- Result: storyboard.json validates, 0 schema errors, 10 shots, 67 s on the clock, 192 words. Text and subtitle match on every shot. At the measured v1 pace of about 1.9 words a second, the voice alone would be about 99 s, and the cut would pass 90 s.
- Not kept as a run: do not call the speech model on v2 until the lines are shorter or a cut over 90 s is accepted. Several subtitles are over 80 characters, so the later burn-in will need a split. That does not block the storyboard.

## 2026-11-26 v2 to v3, words shortened, not spoken

- Reason: The count is 129 words, about 68 seconds at the measured pace. Show the lines before speaking them.
- Hypothesis: if the continuous voice is kept and only extra phrases are removed, the line count can fall to 115–130 words and the cut can stay inside 90 seconds.
- Change: narration text and the matching subtitle on all 10 shots. No picture prompt, shot, or seed was changed. No model was called.
- Result: 129 words. At the measured pace of about 1.9 words a second, the voice is about 68 seconds, inside the 67-second shot clock with only a small overrun on the longer lines.
- Decision: wait. Show the lines before any Gemini TTS call.

## 2026-11-26 Ages made culturally realistic, not spoken

- Hypothesis: The ages in the lines and the picture prompts can match a real ceremony.
- Reason: Keep fourteen for the boy and the later adult ages. Show the lines before speaking them.
- Change: the boy is fourteen, not a toddler. The daughter is twelve, not four. The man is 18, 25, 32, then 42. s02 now says "At fourteen." Matching picture prompts were changed. No model was called.
- Result: storyboard.json validates, 0 schema errors. Narration is 127 words. Text and subtitle still match on every shot.
- Decision: show the lines before any Gemini TTS call.

## 2026-11-26 v3 speech started, daily cap stopped it

- Hypothesis: The accepted 127-word lines can be spoken in one run.
- Reason: The daily cap stopped the run. Speak only the six missing shots later.
- Change: the accepted 127-word lines were sent to Gemini TTS, voice Kore, style calm. No picture prompt was changed.
- Result: s01 is 4.19 s, s08 is 7.22 s, s09 is 5.28 s, and s10 is 7.83 s. Those four match the current lines. s02 through s07 returned HTTP 429, 10 requests per day, retry in about 18 hours. The radio file was not rebuilt.
- Decision: speak only the six missing shots after the cap resets, then rebuild the radio cut.

## 2026-11-26 v3 voice completed and radio cut rebuilt

- Hypothesis: A second free key can finish the six missing shots without re-speaking the four that saved.
- Reason: Keep this voice. The radio file from these ten lines is the one the film uses, after the later s10 line.
- Change: one smoke line on a second free Gemini account, then s02 through s07. s01 and s08 through s10 were already current, so they were not spoken again. The radio cut was rebuilt from all ten.
- Result: spoken lengths are s01 4.19 s, s02 5.80 s, s03 4.61 s, s04 6.62 s, s05 7.52 s, s06 5.13 s, s07 5.25 s, s08 7.22 s, s09 5.28 s, s10 7.83 s. outputs/final/radio_9x16.mp4 is 71.96 s. Video and audio match. s05, s08, and s10 ran past their storyboard lengths.
- Decision: keep this cut. The author listens before any picture run.

## 2026-11-26 One still from the official FLUX Space

- Hypothesis: The official FLUX.2-klein-4B Space can draw s01 at 512, 4 steps, seed 4101.
- Reason: The file saved. Look at it before sending the other nine.
- Change: s01 was drawn on the Black Forest Labs FLUX.2-klein-4B Hugging Face Space, which runs on ZeroGPU. Size 512, 4 steps, seed 4101. No money and no local GPU.
- Result: outputs/keyframes/s01.png is a 512 by 512 picture of the empty room. The other nine shots were not sent.
- Decision: the author looks at s01 before the other nine are drawn.

## 2026-11-26 Jebena shape written into the picture lines, not drawn

- Hypothesis: Naming the pot's shape in the prompt is enough to replace the teapot.
- Reason: Do not draw yet. The first s01 file stays until a new one is accepted.
- Change: the shared style line and every picture line that shows the pot now say tall thin neck, round belly, side spout, small lid, and no teapot handle. Spoken lines were not changed. No model was called.
- Result: the first s01 file is from the shorter wording. It stays on disk until a new s01 is accepted.
- Decision: show the new wording before any new picture call.

## 2026-11-26 s01 drawn again with the pot shape

- Hypothesis: The same seed and the shape words remove the teapot handle.
- Reason: The neck grew. The handle stayed. Words alone were not enough.
- Change: the same Space, seed 4101, 512, 4 steps. The prompt now names the tall thin neck, round belly, side spout, small lid, and no teapot handle. No other shot was sent.
- Result: outputs/keyframes/s01.png was replaced. The neck is taller. A handle is still on the pot.
- Decision: the author looks before any other picture is drawn.

## 2026-11-26 s01 drawn from a photo of a real jebena

- Hypothesis: A CC0 photo of a jebena, with the word teapot removed, makes s01 follow that pot.
- Reason: Keep that s01. The pot follows the photo, including the handle that is in the photo.
- Change: the word teapot was removed from the picture lines. A public-domain photo, assets/jebena_ref.jpg, was uploaded with s01. Same Space, seed 4101, 512, 4 steps. No other shot was sent.
- Result: outputs/keyframes/s01.png was replaced. The pot now follows the photo: tall neck, round belly, side spout, stopper, and straw ring. The photo itself has a loop handle, and the picture kept that handle.
- Decision: the author looks before any other picture is drawn.

## 2026-11-26 Nine stills, s10 refused

- Hypothesis: The same Space can draw s02 through s10 on a free login.
- Reason: s02 through s09 saved. s10 did not. Do not keep calling it on that quota.
- Change: a free Hugging Face read token was used on the same FLUX Space. s02, s05, s07, s08, and s09 included the jebena photo. s03, s04, and s06 did not. s01 was not redrawn.
- Result: outputs/keyframes/s02.png through s09.png are saved. s10 returned an empty error three times, with and without the photo. The 9B Space returned HTTP 500.
- Decision: the author looks at s02 through s09. s10 is still missing.

## 2026-11-26 The last shot is a son

- Hypothesis: Replacing the daughter with a son, and not serving him coffee, is the last shot the author will accept.
- Reason: The line was spoken. The picture was still refused on the Space.
- Change: the author did not want the daughter. s10 now says his son. The spoken line is "When my son runs past, I call him back." The picture line says a fourteen-year-old son in a mustard shirt.
- Result: the new line was spoken. s10 is 7.21 s. The radio file was rebuilt at 71.35 s. The s10 picture was refused again, and a shot that had already succeeded was refused the same way. The free GPU minutes are used up.
- Decision: s01 through s09 stay. The s10 picture waits.

## 2026-11-26 s10 drawn on the other login

- Hypothesis: One s10 call on the other login can save the missing still.
- Reason: The file saved. The author looks before any edit.
- Change: one picture only, s10, on the FLUX Space, with the jebena photo. The other shots were not sent.
- Result: outputs/keyframes/s10.png is saved.
- Decision: the author looks, then the stills are edited on this PC.

## 2026-11-26 The new Cloudflare account draws s10

- Hypothesis: The new account's multipart FLUX call can draw s10 with the pot photo.
- Reason: It saved. The son is not holding a cup. This replaces the Space file.
- Change: one picture, s10, on the new Cloudflare account, model flux-2-klein-4b, with the jebena photo. The token verified as active. The other shots were not sent.
- Result: the old account's HTTP 401 did not repeat. outputs/keyframes/s10.png was replaced. The father looks older and the son looks like a teenager. The son is not holding a cup.
- Decision: the author looks at this s10 before the edit.

## 2026-11-26 Cloudflare redraws the stills from the words

- Hypothesis: Words alone, on the working account, can redraw the stills the author rejected.
- Reason: Eight files saved. s03 was flagged. s10 was left as accepted.
- Change: s01, s02, and s04 through s09 were drawn again on Cloudflare from the picture lines only. No reference photo was sent. s10 was left as the accepted picture. s03 was not replaced.
- Result: those eight files were saved. s03 returned HTTP 400, code 3030, output flagged. The earlier s03 file stays.
- Decision: the author looks through the folder. The edit waits for that look.

## 2026-11-26 The pot shots follow the photo

- Hypothesis: Attaching the pot photo fixes the pot shots without redrawing s10 or s03.
- Reason: Five files were replaced. s08 was flagged, so the words-only s08 stays. The stills are locked.
- Change: s01, s02, s05, s07, and s09 were drawn again on Cloudflare with assets/jebena_ref.jpg. s08 was sent the same way. s10 was not sent again. s03 was not sent.
- Result: those five files were replaced. s08 returned HTTP 400, code 3030, output flagged, so the words-only s08 stays. s10 stays the accepted picture.
- Decision: the stills are locked. The film uses the files on disk, including the older s03 and the words-only s08.

## 2026-11-26 The slow-move film

- Hypothesis: Locked stills, the existing voice, and a quiet tone can make both ratios on this PC.
- Reason: Both films are 73.59 s. No new stills.
- Change: each locked still moves slowly for the length of its spoken line, with the English subtitle burned in. A 3 s card reading "Made with AI" follows. The voice is the existing narration. A quiet tone sits under it. Both 1080x1920 and 1920x1080 were made on this PC. The radio file was not replaced.
- Result: outputs/final/film_9x16.mp4 and outputs/final/film_16x9.mp4. Each file is 73.59 s. Picture and sound end together.
- Decision: the author watches these two files. No new stills.

## 2026-11-26 Wan on s02 only

- Hypothesis: One Wan clip of s02 is worth putting in the film.
- Reason: The clip is 5.06 s and square. It is not in the film.

## 2026-11-26 The shot stage owns the slow move

- Hypothesis: `make film` can rebuild both ratios from the locked stills without calling Wan or Gemini.
- Change: pipeline/shots.py writes one Ken Burns mp4 per shot. pipeline/assemble.py reads those files, burns the subtitles, and writes both ratios. The Wan trial was moved to outputs/shots/wan/s02.mp4.
- Result: narration was a cache hit on all 10 shots. All 10 stills were ready. Ten Ken Burns clips were written. The tone is 73.59 s. Both films were written again at 73.59 s.
- Reason: This is the path the one command runs. The Wan clip stays out.

- Change: one image-to-video call, s02 only, on the Wan 2.2 Space. The still was s02.png. The motion line was "Steady camera, dark coffee streams smoothly into the cup, white steam curls upward." 4 steps, 5 s, seed 4102. The other shots were not sent.
- Result: the first read used the old result address and saved nothing. The second read saved the clip. It is 640x640, 5.06 s, and has no sound. It now sits at outputs/shots/wan/s02.mp4 so the shot stage does not treat it as the film shot.
- Decision: the author watches that clip before any other shot is sent.
