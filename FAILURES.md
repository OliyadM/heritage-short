# Failures

## Cloudflare Workers AI refuses this account

Date: Thu 26 Nov 2026.

What we tried: the documented text call to @cf/meta/llama-3.1-8b-instruct and the documented multipart call to @cf/black-forest-labs/flux-2-klein-4b. Also the gateway header, the JSON envelope, and an encoded @ in the path. Tokens were active user tokens with Workers AI Read and Edit, including one created from the dashboard button "Create a Workers AI API Token". The account id matched the Workers AI REST page.

What came back: HTTP 401, code 10000, Authentication error. Verify on those user tokens returned HTTP 200. The picture call never reached the model. A billing failure would have been 402. A bad multipart body on a working account would have been 400 or 500.

What we did: stopped. Another token on this same account is not a fix.

What replaced it: a different Cloudflare account accepted the same multipart FLUX call. That account drew the locked stills except s03. The 401 on the first account stands. Kaggle was not used.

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

## deAPI accepted the key and reported no balance

Date: Thu 26 Nov 2026.

What we tried: one 512 picture, shot s01, model Flux_2_Klein_4B_BF16, on api.deapi.ai. Kaggle and Colab had already refused a free GPU.

What came back: HTTP 422, code insufficient_balance, "Not enough balance." No image was saved. Their public page says a new account gets $5 with no card. This account did not have that balance.

What we did: stopped. No further picture calls until the dashboard shows a balance above zero.

## Text did not make FLUX draw a jebena

Date: Thu 26 Nov 2026.

What we tried: s01 on the FLUX.2-klein-4B Space, twice, from words only. The second prompt spelled a tall thin neck, a round belly, a side spout, a small lid, and "no teapot handle."

What came back: a teapot both times. The second picture grew a taller neck and kept a handle. The words "no teapot handle" did not remove the handle.

What we did: removed the word teapot from the picture lines and sent a public-domain photo of a real jebena with s01. That result is in EXPERIMENTS.md. The pot shots that stayed were later drawn with that photo. s08 was flagged when the photo was attached, so its words-only still remains.

## The free anonymous GPU time ran out

Date: Thu 26 Nov 2026.

What we tried: s02 through s10 on the same FLUX.2-klein-4B Space, after s01 was accepted. Pot shots were going to include the jebena photo. A text-only call was tried as well.

What came back: the Space answered in a few seconds with an empty error. No new picture was saved. Hugging Face gives an anonymous caller about 2 minutes of ZeroGPU time a day. The earlier s01 draws used that time. The same empty error is what this limit returns.

What we did: stopped. s01 stays. The other nine wait for a free Hugging Face login token in .env, named HF_TOKEN. No token was present. The token was not requested in chat.

The token was added later. Some later stills saved, and s10 still returned an empty error on that Space. The 9B Space returned HTTP 500 for that shot.

What replaced it: s10 was drawn on the new Cloudflare account with the pot photo. The file is outputs/keyframes/s10.png. The son is not holding a cup.
