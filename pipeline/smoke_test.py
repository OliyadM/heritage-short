"""One call each to Gemini text, Gemini speech, and Cloudflare FLUX."""

from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from pipeline.common import ROOT, log_call

GEMINI_TEXT_MODEL = "gemini-3.8-flash"
GEMINI_TTS_MODEL = "gemini-3.8-flash-tts"
FLUX_MODEL = "@cf/black-forest-labs/flux-2-klein-4b"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta"
SMOKE_DIR = ROOT / "outputs" / "smoke"
TIMEOUT_S = 120


def _redact(text: str) -> str:
    secret_values = [
        os.environ.get("GEMINI_API_KEY", ""),
        os.environ.get("CLOUDFLARE_API_TOKEN", ""),
        os.environ.get("CLOUDFLARE_ACCOUNT_ID", ""),
    ]
    cleaned = text
    for secret in secret_values:
        if secret:
            cleaned = cleaned.replace(secret, "[redacted]")
    return cleaned[:500]


def _post(url: str, payload: bytes, headers: dict[str, str]) -> tuple[int, bytes, str]:
    request = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
            return response.status, response.read(), response.headers.get("content-type", "")
    except urllib.error.HTTPError as exc:
        body = exc.read()
        raise RuntimeError(f"HTTP {exc.code}: {_redact(body.decode('utf-8', errors='replace'))}") from exc


def _log(
    stage: str,
    provider: str,
    model: str,
    params: dict,
    started: float,
    status: str,
    error: str | None,
) -> None:
    log_call(
        {
            "ts": datetime.now(timezone.utc).isoformat(),
            "stage": stage,
            "shot_id": "smoke",
            "provider": provider,
            "model": model,
            "params": params,
            "seed": None,
            "input_hash": None,
            "cache_hit": False,
            "latency_s": round(time.perf_counter() - started, 3),
            "gpu_minutes": 0,
            "cost_estimate_usd": 0,
            "status": status,
            "error": error,
        }
    )


def _gemini_text() -> None:
    started = time.perf_counter()
    params = {"model": GEMINI_TEXT_MODEL}
    try:
        body = json.dumps(
            {"contents": [{"parts": [{"text": "Reply with the single word ready."}]}]}
        ).encode("utf-8")
        status, raw, _ = _post(
            f"{GEMINI_URL}/models/{GEMINI_TEXT_MODEL}:generateContent",
            body,
            {
                "content-type": "application/json",
                "x-goog-api-key": os.environ["GEMINI_API_KEY"],
            },
        )
        data = json.loads(raw)
        text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        SMOKE_DIR.mkdir(parents=True, exist_ok=True)
        (SMOKE_DIR / "text.txt").write_text(text, encoding="utf-8")
        _log("smoke_text", "gemini", GEMINI_TEXT_MODEL, params, started, "ok", None)
        print(f"gemini_text status={status} chars={len(text)} latency_s={round(time.perf_counter() - started, 3)}")
    except Exception as exc:
        _log("smoke_text", "gemini", GEMINI_TEXT_MODEL, params, started, "error", _redact(str(exc)))
        print(f"gemini_text error={_redact(str(exc))}")
        raise


def _audio_bytes(data: dict) -> bytes:
    steps = data.get("steps") or []
    for step in steps:
        for block in step.get("content") or []:
            if block.get("type") == "audio" and block.get("data"):
                return base64.b64decode(block["data"])
    output = data.get("output_audio") or {}
    if output.get("data"):
        return base64.b64decode(output["data"])
    raise RuntimeError("TTS response did not include audio")


def _gemini_tts() -> None:
    started = time.perf_counter()
    params = {"model": GEMINI_TTS_MODEL, "voice": "Kore"}
    try:
        body = json.dumps(
            {
                "model": GEMINI_TTS_MODEL,
                "input": [
                    {
                        "type": "user_input",
                        "content": [
                            {
                                "type": "text",
                                "text": "This is a smoke test.",
                                "annotations": [
                                    {"type": "speech_metadata", "style": "calm"}
                                ],
                            }
                        ],
                    }
                ],
                "response_format": {"type": "audio"},
                "generation_config": {"speech_config": [{"voice": "Kore"}]},
            }
        ).encode("utf-8")
        status, raw, _ = _post(
            f"{GEMINI_URL}/interactions",
            body,
            {
                "content-type": "application/json",
                "x-goog-api-key": os.environ["GEMINI_API_KEY"],
            },
        )
        audio = _audio_bytes(json.loads(raw))
        SMOKE_DIR.mkdir(parents=True, exist_ok=True)
        (SMOKE_DIR / "speech.wav").write_bytes(audio)
        _log("smoke_tts", "gemini", GEMINI_TTS_MODEL, params, started, "ok", None)
        print(f"gemini_tts status={status} bytes={len(audio)} latency_s={round(time.perf_counter() - started, 3)}")
    except Exception as exc:
        _log("smoke_tts", "gemini", GEMINI_TTS_MODEL, params, started, "error", _redact(str(exc)))
        print(f"gemini_tts error={_redact(str(exc))}")
        raise


def _image_bytes(raw: bytes, content_type: str) -> bytes:
    if content_type.startswith("image/"):
        return raw
    data = json.loads(raw)
    if data.get("success") is False:
        raise RuntimeError(_redact(json.dumps(data.get("errors"))))
    result = data.get("result") or {}
    image = result.get("image") if isinstance(result, dict) else None
    if not image and isinstance(result, str):
        image = result
    if not image:
        raise RuntimeError("FLUX response did not include an image")
    return base64.b64decode(image)


def _cloudflare_image() -> None:
    started = time.perf_counter()
    params = {"model": FLUX_MODEL, "width": 512, "height": 512}
    boundary = "----heritage-smoke"
    parts = []
    for name, value in (("prompt", "a plain red circle on a white background"), ("width", "512"), ("height", "512")):
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n"
        )
    body = ("".join(parts) + f"--{boundary}--\r\n").encode("utf-8")
    account = os.environ["CLOUDFLARE_ACCOUNT_ID"]
    url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{FLUX_MODEL}"
    try:
        status, raw, content_type = _post(
            url,
            body,
            {
                "authorization": f"Bearer {os.environ['CLOUDFLARE_API_TOKEN']}",
                "content-type": f"multipart/form-data; boundary={boundary}",
            },
        )
        image = _image_bytes(raw, content_type.split(";")[0].strip())
        SMOKE_DIR.mkdir(parents=True, exist_ok=True)
        (SMOKE_DIR / "image.png").write_bytes(image)
        _log("smoke_image", "cloudflare", FLUX_MODEL, params, started, "ok", None)
        print(f"cloudflare_image status={status} bytes={len(image)} latency_s={round(time.perf_counter() - started, 3)}")
    except Exception as exc:
        _log("smoke_image", "cloudflare", FLUX_MODEL, params, started, "error", _redact(str(exc)))
        print(f"cloudflare_image error={_redact(str(exc))}")
        raise


def main() -> None:
    load_dotenv(ROOT / ".env")
    missing = [
        name
        for name in ("GEMINI_API_KEY", "CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN")
        if not os.environ.get(name)
    ]
    if missing:
        raise SystemExit(f"missing env: {', '.join(missing)}")
    errors = 0
    for call in (_gemini_text, _gemini_tts, _cloudflare_image):
        try:
            call()
        except Exception:
            errors += 1
    if errors:
        raise SystemExit(f"smoke failed calls={errors}")
    print("smoke ok")


if __name__ == "__main__":
    main()
