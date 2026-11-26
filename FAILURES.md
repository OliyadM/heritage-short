# Failures

## Cloudflare Workers AI refuses this account

Date: Thu 26 Nov 2026.

What we tried: the documented text call to @cf/meta/llama-3.1-8b-instruct and the documented multipart call to @cf/black-forest-labs/flux-2-klein-4b. Also the gateway header, the JSON envelope, and an encoded @ in the path. Tokens were active user tokens with Workers AI Read and Edit, including one created from the dashboard button "Create a Workers AI API Token". The account id matched the Workers AI REST page.

What came back: HTTP 401, code 10000, Authentication error. Verify on those user tokens returned HTTP 200. The picture call never reached the model. A billing failure would have been 402. A bad multipart body on a working account would have been 400 or 500.

What we did: stopped. Another token on this same account is not a fix. Stills will be drawn on Kaggle. The failed calls are the reason B3 did not finish as a three-provider smoke.

## Gemini text was busy once

Date: Thu 26 Nov 2026.

What we tried: gemini-3.8-flash, one short prompt.

What came back: HTTP 503, high demand.

What we did: left it. The speech call on the same key succeeded, and the film narration does not need the text model. Retry only if script.py is used.

## Account token string was not live

Date: Thu 26 Nov 2026.

What we tried: a cfat_ value copied into .env, checked with both verify endpoints.

What came back: HTTP 401, code 1000, Invalid API Token.

What we did: discarded that string. It does not change the 10000 result on the earlier live user tokens.

## Gemini speech allows 3 requests a minute

Date: Thu 26 Nov 2026.

What broke: shot s08 returned HTTP 429. The message said the free tier allows 3 requests per minute for gemini-3.8-flash-tts, and to retry in 28 s. The first retry waits were 2, 4 and 8 s, so they failed inside the same minute.

What we did: waited, spoke s08, and changed the stage so a 429 waits 35 s and a new call leaves 21 s before the next one. The rerun used the nine files already saved. All 10 shots are now on disk.

## Gemini speech also allows 10 requests a day

Date: Thu 26 Nov 2026.

What broke: after the lines were accepted, a new speech run was started. s01 was already saved. s02 through s07 returned HTTP 429. The message said the free tier allows 10 requests per day for gemini-3.8-flash-tts, and to retry in about 18 hours. Waiting 35 s does not help a daily cap, so the stage now stops on that message instead of retrying.

What still landed: s01, s08, s09, and s10 match the current lines. s02 through s07 were still the older voice, so the radio file was not rebuilt on that mix.

What we did next: a second free Gemini account the author already had spoke those six shots. One short smoke call returned audio of 0.97 s, then s02 through s07 were spoken. The radio cut was rebuilt from all ten current lines.
