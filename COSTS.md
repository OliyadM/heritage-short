# Costs

## Latency and GPU minutes

Measured from the runs that produced the files on disk. A blank GPU cell means the provider did not report minutes.

| Stage | What ran | Latency | GPU minutes |
| --- | --- | --- | --- |
| script | Hand-written storyboard. No model call. | 0 | 0 |
| narration | Gemini TTS, 10 current lines, plus the six-shot refill on the second key. Smoke calls 4.834 s and 0.97 s. The ten film lines include 4.734, 5.888, 6.014, 10.029, 4.527, 7.562, 9.139, 6.353, 13.242, 6.426 s on the first key, and 5.725, 5.032, 5.288, 4.980, 6.890, 4.754 s on the refill. | about 74 s of waiting on the first ten, plus about 32 s on the refill | 0 |
| keyframes | Cloudflare and one Hugging Face still. The stage script only checks files, so those draws were not given a per-call latency in runs.jsonl. | not recorded per still | not reported |
| shots | Ken Burns on this PC for all 10 shots. One Wan trial on s02 returned in 46.247 s and is not in the film. An earlier read of that same call failed in 18.959 s and saved nothing. | Wan wall time 46.247 s | Wan minutes not reported. Ken Burns is 0 |
| music | Sine tone on this PC. ACE-Step did not run. | under 1 s | 0 |
| assemble | Both films encoded on this PC from the shot clips, the voice, and the tone. | local encode | 0 |

The current radio file is 70.59 s. Each picture film is 73.59 s, which is the voice cut plus the 3 s end card. An older radio file of 71.96 s was the cut before the last s10 line.

## List-price equivalent

| Tool | List price found | Spent |
| --- | --- | --- |
| Gemini 3.8 Flash TTS | The pricing page listed input and output as free of charge. | $0 |
| Cloudflare FLUX.2 klein 4B | 10,000 neurons per day on the free allocation. The API did not return a neuron count for these calls. | $0 |
| Hugging Face FLUX Space | ZeroGPU, no charge for the stills that saved. | $0 |
| Hugging Face Inference Providers | A free account has no included credits. Not used. | $0 |
| Wan 2.2 Space | ZeroGPU. One s02 trial. Minutes were not reported. | $0 |
| deAPI Flux Klein | $0.0019 per 512 image on the public page, and $5 of starting credits. The account had no balance. No image was made. | $0 |
| ACE-Step | Not run. | $0 |
| FFmpeg on this PC | Local encode of the shots, the tone, and both films. | $0 |

Frontier access on this project was the free tier of each tool above. Kaggle refused phone verification, so the notebook was not run. Colab had no free GPU. Gemini text gemini-3.8-flash returned HTTP 503. gemini-3.1-flash-lite returned HTTP 200 on one smoke prompt and was not used for the film.

## Limits found

Checked Thu 26 Nov 2026.

- Gemini 3.8 Flash and Gemini 3.8 Flash TTS: the pricing page listed input and output as free of charge. One smoke speech call took 4.834 s. The Buna narration made 10 successful speech calls. Their latencies were 4.734, 5.888, 6.014, 10.029, 4.527, 7.562, 9.139, 6.353, 13.242 and 6.426 s, about 74 s of waiting in total. The free tier allows 3 speech requests a minute, and also 10 speech requests a day. A later run on the same day was refused for about 18 hours. The stage waits out the minute limit and stops on the day limit.
- A second free Gemini account finished the voice. One smoke call was 0.97 s. The six new speech calls took 5.725, 5.032, 5.288, 4.980, 6.890, and 4.754 s.
- Radio cut: outputs/final/radio_9x16.mp4 is 70.59 s. No GPU minutes. The 71.96 s file was the cut before the last s10 line. The earlier 68.24 s file was the 84-word cut.
- Cloudflare Workers AI: 10,000 neurons per day is the published free allocation. The first account returned HTTP 401. A later account drew the locked stills except s03. The API did not return a neuron count.
- Hugging Face Inference Providers: a free account has no included credits (pricing page, and a staff reply on 8 Oct 2026). Not used.
- Kaggle: the GPU tips page says 30 hours a week or sometimes more, for a phone-verified account. Phone verification was refused, and Colab had no free GPU. notebooks/flux_keyframes.ipynb was not run.
- deAPI: the public page lists $5 of starting credits and $0.0019 per 512 image. One s01 request returned insufficient balance. No image was made and nothing was spent.
- Hugging Face ZeroGPU: the FLUX.2-klein-4B Space drew stills at no charge until the free minutes ran out. s03 on disk is from that Space. Later stills were drawn on Cloudflare.
- Slow-move films: outputs/final/film_9x16.mp4 and outputs/final/film_16x9.mp4 are encoded on this PC. No GPU minutes and no API charge. Each file is 73.59 s.
- Wan 2.2 on the ZeroGPU Space: one s02 clip, 5.06 s, 640x640. The call returned in 46.247 s. Cost recorded as $0. GPU minutes were not reported. The clip is parked and is not in the film.
