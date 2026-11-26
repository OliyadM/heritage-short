# Costs

## Latency and GPU minutes

## List-price equivalent

## Limits found

Checked Thu 26 Nov 2026.

- Gemini 3.8 Flash and Gemini 3.8 Flash TTS: the pricing page listed input and output as free of charge. One smoke speech call took 4.834 s. The Buna narration made 10 successful speech calls. Their latencies were 4.734, 5.888, 6.014, 10.029, 4.527, 7.562, 9.139, 6.353, 13.242 and 6.426 s, about 74 s of waiting in total. The free tier allows 3 speech requests a minute, and also 10 speech requests a day. A later run on the same day was refused for about 18 hours. The stage waits out the minute limit and stops on the day limit.
- A second free Gemini account finished the voice. One smoke call was 0.97 s. The six new speech calls took 5.725, 5.032, 5.288, 4.980, 6.890, and 4.754 s.
- Radio cut: outputs/final/radio_9x16.mp4 is 71.96 s. No GPU minutes. The earlier 68.24 s file was the 84-word cut and has been replaced.
- Cloudflare Workers AI: 10,000 neurons per day is the published free allocation. This account made no successful call, so no neurons were spent. The API is not used.
- Hugging Face Inference Providers: a free account has no included credits (pricing page, and a staff reply on 8 Oct 2026). Not used.
- Kaggle: the GPU tips page says 30 hours a week or sometimes more, for a phone-verified account. This account's remaining hours have not been read yet. The stills notebook has not run.
