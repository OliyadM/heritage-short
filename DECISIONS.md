# DECISIONS: Buna

Read after SPEC.md. This records what has been decided, so nobody (human or agent) re-decides it. Last updated: Thu 26 Nov, 15:30 EAT. Deadline: Thu 26 Nov, 23:59 EAT.

## 1. Time-boxed plan (hard cut-offs, because the GPU queue is the main risk)

The 12:00–14:30 slots passed while Cloudflare was being tested. The clock below starts from 15:30.

| By (EAT) | Do |
| --- | --- |
| 16:15 | B4: narration + radio cut. Send the audio to the 3 test people. |
| 16:15–17:15 | Keyframes on Kaggle: one test picture, then all 10 shots. |
| 17:15 | ACE-Step, 3 candidates per cue. Wan only for s02, s09, s10. |
| 19:00 | CUT-OFF: any shot without a Wan clip uses Ken Burns. No waiting past this. |
| 19:00–20:00 | Full assembly, both ratios. Rough cut plays. |
| 20:00–20:45 | Test 2, if the rough cut exists. Apply their clear fixes. |
| 20:45–21:30 | Cache demo, README, ARCHITECTURE, COSTS, report, public post, walkthrough (max 5 min). |
| 21:30 | Submit both assignments. The time until 23:59 is the safety buffer. |

Cut first if time runs out: ceiling work, Amharic, extra music candidates, extra Wan clips. Never cut: user tests, runs.jsonl, consent note, the cache demo.

## 2. The film (decided)

Title: Buna. Length: 67 s of shots + 3 s end card = 70 s. Ratios: 9:16 (main) and 16:9.

Language: English narration and English subtitles. Amharic is ceiling work only.

Logline: a man keeps answering his family's coffee-ceremony invitation with "later", until her hands shake and he takes the jebena himself.

Idea spoken in the film: "later" is never the place you left. The proverb "everything changes" was taken out of the voice after the first radio cut, so the ending has one feeling. The cost stays: her hands can no longer pour steadily. She is not dead. The ending is a choice, not luck.

Act 1 Abol (s01-s03, 18 s): safety. Warm morning light. The mother pours, the boy sits.

Act 2 Tona (s04-s07, 27 s on the clock): the distance grows. At 18 he is at the table with books. At 25 he is at a laptop desk. At 32 he walks past the doorway. Her hands keep waiting.

Act 3 Baraka (s08-s10, 22 s): warm light returns. Her hands tremble, he takes the jebena, he pours for his own son.

Narration v1 was 84 words and was spoken. v2 was 192 words and was not spoken, because it would pass 90 seconds. v3 is 127 words, one continuous voice, text and subtitle the same on every shot, now spoken. The file is outputs/final/radio_9x16.mp4, 71.96 s. Voice: Gemini TTS, Kore, calm, never a clone.

Music: 3 instrumental cues, D minor, 64-68 bpm. m01 warm theme (s01-s03), m02 fragmented and cooler (s04-s07), m03 theme returns warmer (s08-s10). Quiet under the voice, ducked.

Echo: the boy's mustard shirt returns on his son.

## 3. Characters (all fictional and AI-generated)

boy (fourteen, mustard shirt, dark green trousers), man (face only in the character description; clothes and ages live in each image prompt: 18 white school shirt, 25 grey shirt with laptop and badge, 32 olive jacket and phone, 42 white embroidered-collar shirt with a little grey at the temples), mother_hands (hands only, silver rings, white cotton sleeve, face never shown), son (seventeen, mustard shirt, not served coffee). The daughter was removed. The author did not want her in the last shot, and the son is not given a cup.

The man's face appears in only a few shots. Keep it that way. Consistency of his face across ages is the biggest risk.

## 4. Look

style_block in storyboard.json is the single source of truth.

Concept exploration was done by hand in the Gemini app (a Nano Banana image of three panels; Omni video only if it was tried). It is reference only and is NOT in the final film. The old-man panel from that sheet is superseded: the man is 42 at the end, not old.

## 5. Pipeline behaviour (clarifies SPEC.md, follow these)

make film starts at validate. script.py is an optional helper under make draft, not part of make film.

Stills use FLUX.2 [klein] 4B, Apache 2.0, in notebooks/flux_keyframes.ipynb on a Kaggle T4. The picture is 512, float16, 4 steps. The PC does not call Cloudflare. The first Kaggle run is one picture, s01. The full set runs only after that picture appears. keyframes.py reads outputs/keyframes/. A missing still is a logged error. There is no invented picture. Hugging Face hosted inference is not used.

Every image_prompt must stand alone. Image models do not remember the previous shot. The keyframes stage prepends style_block and the descriptions of the shot's character_ids. No prompt may say "same as the previous shot". (s04-s06 were fixed for this.)

duration_s in storyboard.json is authoritative. Assembly uses max(duration_s, narration_seconds + 0.8). Log a line whenever it overrides.

Wan clips are about 5 s but some shots are 6-8 s. For a shot longer than its clip: hold the last frame with a very slow zoom for the remainder. Decide the exact method in B7 and record it in ARCHITECTURE.md.

Kaggle outputs are copied into outputs/ and found by hash. Missing output means Ken Burns (video) or the placeholder track (music), and the fallback use is logged.

Subtitles: burned in, 2 lines maximum, about 40 characters per line, inside the safe area. s08 and s09 need two lines.

End card: text "Made with AI", 3 s, white on dark.

Log every model call in runs.jsonl. One change per experiment, fixed seed.

## 6. Status against BACKLOG.md

Done: A1 (DESIGN.md), A2 (ETHICS.md), A4 and A5 (storyboard.json v3 validates, 0 schema errors, 10 shots, 67 s on the clock, 127 narration words), A8 (music cues in storyboard). B1 and B2 are in the repo. make validate passes.

A3 does not apply: the story is the author's own.

B3 is partial. Gemini speech returned HTTP 200. Gemini text returned HTTP 503 once. The Cloudflare picture call failed and is dropped. See FAILURES.md.

B4 radio cut is rendered: outputs/final/radio_9x16.mp4, 71.96 s, black picture, the 127-word voice, quiet placeholder tone. Video and audio match. The first free account hit 10 speech requests a day, so the six missing shots were spoken on a second free account the author already had.

## 7. Test people (design test 1 and 2)

Brother, sister, one friend. Record their roles and whether they fit the audience (people who work long hours) in DESIGN.md.

## 8. Risks to watch

v3 narration is spoken. The radio cut is 71.96 s, inside 90 s. s05, s08, and s10 grew past their storyboard lengths because the voice needed the extra time.

Wan on a free Kaggle T4 is slow. Plan for Ken Burns on most shots. The Wan cut-off is 19:00, because no Kaggle session had been started at 15:30.

The stills model needs about 13 GB. One Kaggle T4 has 16 GB, and the two T4 cards are separate. The picture lines now spell the jebena shape: tall thin neck, round belly, side spout, small lid, no teapot handle. The model did not know the word on its own. s01 was drawn once before that wording and is not the kept picture.

Cloudflare Workers AI on this account is closed. Do not make another token for it.

Each model call must be logged, or the Measurement and Software criteria lose points.
