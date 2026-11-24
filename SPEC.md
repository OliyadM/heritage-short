# SPEC: Heritage Short Pipeline (v0.1)

Deadline: Thu 26 Nov 2026, 23:59 EAT. Both submissions.
Status: story fields marked TBD are filled in once the story is chosen.

## 1. Goal and audience
- Story: TBD (one sentence)
- Audience: TBD (who, where they watch, one feeling at the end)
- Narration language: TBD
- Output: 60-90 s film, 9:16 and 16:9, narration, English subtitles, original score ducked under voice, AI end card.
- The pipeline is story-agnostic: any valid storyboard.json produces a film.

## 2. Definition of done (maps to grading)
Assignment 1 (repo + report):
- [ ] One documented command (`make film`) runs end to end from a clean clone
- [ ] storyboard.json validated against schema/ before every run
- [ ] Hash-based caching: changing one shot regenerates only that shot
- [ ] Retries with backoff; per-shot attempt limit (3) then fallback
- [ ] No secrets committed (.env ignored, .env.example committed)
- [ ] runs.jsonl has one line per model call
- [ ] README, ARCHITECTURE, DESIGN (2 user tests), EXPERIMENTS (>=10), FAILURES, COSTS, ETHICS
- [ ] Report (PDF/Word/link)

Assignment 2 (manual):
- [ ] Vertical + horizontal MP4, public links, no login
- [ ] Walkthrough <= 5 min, one shot regenerated live
- [ ] Public post with platform AI label on
- [ ] GATE: consent recorded in ETHICS.md for any real person's face or voice

## 3. Principles
1. Contract first: stages talk only through storyboard.json and files in outputs/.
2. Everything in the final film comes from a script in the repo. Manual tools are for exploring only.
3. Cache key = hash(relevant storyboard fields + model + params + seed).
4. Log every model call to runs.jsonl.
5. One change per experiment, fixed seed, write the result in EXPERIMENTS.md.
6. Every stage has a fallback so the film always finishes.
7. Write FAILURES.md and EXPERIMENTS.md entries the moment something happens.

## 4. Repo skeleton
```
README.md
SPEC.md
Makefile                 targets: setup, validate, smoke, script, keyframes, shots, music, narration, assemble, film
.env.example             GEMINI_API_KEY, CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN
.gitignore               .env, __pycache__, large temp files
storyboard.json
schema/storyboard.schema.json
pipeline/
  common.py              load+validate storyboard, hashing, cache, retry, log_call()
  smoke_test.py          one call per provider, logs latency
  script.py              Gemini: draft/translate storyboard text
  keyframes.py           Cloudflare FLUX: reference sheet, then one keyframe per shot
  shots.py               reads keyframes, uses Wan outputs if present, else Ken Burns fallback
  music.py               reads ACE-Step outputs if present, else placeholder track
  narration.py           Gemini TTS, one file per shot
  assemble.py            FFmpeg: cut, subtitles, duck, loudnorm, end card, both ratios
notebooks/
  wan_shots.ipynb        Kaggle: reads storyboard + keyframes, writes clips
  acestep_music.ipynb    Kaggle: reads music cues, writes candidates
outputs/                 keyframes/ shots/ music/ narration/ final/
runs.jsonl
tests/                   schema validation, cache-hit test, dummy storyboard (2 shots)
DESIGN.md ARCHITECTURE.md EXPERIMENTS.md FAILURES.md COSTS.md ETHICS.md   (headings only until there is evidence)
```

GPU stages (Wan, ACE-Step) run on Kaggle, not on the grader's machine. So `shots.py` and `music.py` look for cached outputs by hash. If missing, they use the fallback and log it. Document this clearly in README and ARCHITECTURE.

## 5. storyboard.json schema (fields)
- meta: title, language, audience, intent, style_block, target_duration_s, aspect_ratios
- characters[]: id, description, reference_image
- shots[]: id, reason, shot_size, duration_s, image_prompt, motion_prompt, seed, character_ids, narration {text, subtitle_en}, fallback ("ken_burns")
- music_cues[]: id, from_shot, to_shot, caption, bpm, key, instrumental, seed
- end_card: text, duration_s

Validation runs before every stage. Invalid storyboard stops the run with a clear error.

## 6. Stage contracts
| Stage | Reads | Writes | Provider | Fallback |
|---|---|---|---|---|
| script | meta | shots text, narration | Gemini Flash | hand-written |
| narration | shots[].narration | narration/<shot>.wav + duration | Gemini TTS | none (required) |
| keyframes | style_block, characters, image_prompt | keyframes/<shot>.png | Cloudflare FLUX | retry, new seed |
| shots | keyframe, motion_prompt | shots/<shot>.mp4 | Wan 2.2 (Kaggle) | Ken Burns on keyframe |
| music | music_cues | music/<cue>.wav | ACE-Step (Kaggle) | placeholder track |
| assemble | all of the above | final/film_9x16.mp4, film_16x9.mp4 | FFmpeg | none |

Shot lengths follow narration durations, so narration runs first.

## 7. Limits to verify on day one (record actual values in COSTS.md)
Gemini free tier, TTS language support for chosen language, Cloudflare daily image allowance, Kaggle GPU hours per week.

## 8. runs.jsonl line
ts, stage, shot_id, provider, model, params, seed, input_hash, cache_hit, latency_s, gpu_minutes, cost_estimate_usd, status, error

## 9. Build order (one Cursor task each, stop at each checkpoint)
1. Skeleton, Makefile, .gitignore, .env.example, common.py (validate, hash, cache, retry, log_call)
2. Schema + 2-shot dummy storyboard + validation test
3. smoke_test.py: one call per provider, logged. CHECKPOINT: runs.jsonl has real lines
4. narration.py + minimal assemble.py (radio cut). CHECKPOINT: radio cut plays, first user test
5. keyframes.py with reference sheet. CHECKPOINT: character recognisable across shots
6. Kaggle notebooks for Wan and ACE-Step, plus Ken Burns fallback in shots.py
7. Full assemble.py: duck, subtitles, loudnorm, end card, both ratios. CHECKPOINT: rough cut
8. Cache test: change one shot, only that shot regenerates (this is the live demo)
9. Docs, README, report, post, walkthrough, submit

## 10. Rules for the coding agent
- Read SPEC.md before every task. Do not change the schema without asking.
- Keep each stage a separate script that takes the storyboard path as input.
- Never print or commit keys. Read them from .env.
- Add a test or a runnable check for every stage.
- After each task, list what changed and what to test.
