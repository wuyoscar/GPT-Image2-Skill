"""Text-to-image through the OpenRouter Images API, independent of OpenAI settings."""
from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
from http.client import HTTPException, HTTPSConnection
from io import BytesIO
import json
from pathlib import Path

from PIL import Image


@dataclass(frozen=True)
class Model:
    name: str
    resolutions: tuple[str, ...] = ("1K", "2K")
    formats: tuple[str, ...] = ()
    backgrounds: bool = False
    qualities: tuple[str, ...] = ()


# Deliberately expose a common subset of /api/v1/images/models. No catalog fetch
# at startup and no automatic substitution when a model becomes unavailable.
MODELS = {
    "google/gemini-nano-banana-3": Model("Nano Banana 3", ("1K", "2K", "4K"), backgrounds=True),
    "bytedance-seed/seedream-5-5": Model("Seedream 5.5", formats=("png", "jpeg"), backgrounds=True),
    "black-forest-labs/flux-3-1-image": Model("FLUX 3.1 Image", ("1K", "2K", "4K"),
                                            ("png", "jpeg"), qualities=("low", "high")),
    "qwen/qwen-image-3-pro": Model("Qwen Image 3 Pro"),
    "minimax/minimax-h3-image": Model("MiniMax H3 Image", ("1K", "2K", "4K"),
                                     ("png", "jpeg", "webp")),
}
ALIASES = {model.name.casefold(): key for key, model in MODELS.items()}
ALIASES["flux 3.1"] = "black-forest-labs/flux-3-1-image"
RATIOS = ("1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9")
SHAPES = {"square": "1:1", "portrait": "2:3", "landscape": "3:2", "wide": "16:9", "tall": "9:16"}


def payload(args: argparse.Namespace) -> dict:
    """Validate explicit choices before requesting an image or reading any files."""
    model = MODELS[args.model]
    if args.image or args.mask:
        raise ValueError("OpenRouter mode supports text-to-image only. Remove references or select a direct GPT Image model.")
    for option, value in (("--complexity", args.complexity), ("--svg-model", args.svg_model),
                          ("--svg-effort", args.svg_effort),
                          ("--moderation", args.moderation), ("--input-fidelity", args.input_fidelity),
                          ("--compression", args.output_compression), ("--user", args.user),
                          ("--frames", args.frame_count), ("--frame-duration", args.frame_duration_ms)):
        if value is not None:
            raise ValueError(f"{option} is unavailable in OpenRouter mode")
    if args.n != 1:
        raise ValueError("OpenRouter mode supports one image per request")

    size = (args.size or "1k").lower()
    if size in SHAPES or size in RATIOS:
        if args.aspect_ratio:
            raise ValueError("specify the aspect ratio only once")
        ratio, resolution = SHAPES.get(size, size), "1K"
    else:
        ratio, resolution = args.aspect_ratio or "1:1", size.upper()
    if resolution not in model.resolutions:
        raise ValueError(f"{model.name} accepts --size {'/'.join(model.resolutions)} or a shape shortcut")

    body = {
        "model": args.model, "prompt": args.prompt, "n": 1,
        "resolution": resolution, "aspect_ratio": ratio,
        "response_format": "b64_json", "provider": {"allow_fallbacks": False},
    }
    if args.quality:
        if args.quality not in model.qualities:
            raise ValueError(f"unsupported --quality for {model.name}. Omit --quality to use its default.")
        body["quality"] = args.quality
    if args.background:
        if not model.backgrounds or (args.background == "transparent" and args.output_format == "jpeg"):
            raise ValueError(f"unsupported --background for {model.name} and this format")
        body["background"] = args.background
    fmt = args.output_format or "png"
    if fmt not in (model.formats or ("png",)):
        raise ValueError(f"unsupported --format for {model.name}. Use {'/'.join(model.formats or ('png',))}.")
    if model.formats:
        body["output_format"] = fmt
    if args.file and Path(args.file).suffix.lower() not in (("." + fmt, ".jpg") if fmt == "jpeg" else ("." + fmt,)):
        raise ValueError(f"output filename must end in .{fmt} for the selected format")
    return body


class ImageError(Exception):
    """Safe diagnostic. Upstream bodies may include prompts, URLs or credentials."""


def generate(body: dict, key: str) -> bytes:
    """Send one POST. Never follow redirects or forward credentials to a media URL."""
    connection = HTTPSConnection("openrouter.ai", timeout=300)
    try:
        connection.request("POST", "/api/v1/images", json.dumps(body).encode(), {
            "Authorization": f"Bearer {key}", "Content-Type": "application/json",
        })
        response = connection.getresponse()
        if response.status != 200:
            reason = {400: "invalid request", 401: "invalid key", 402: "insufficient credit",
                      403: "access denied", 429: "rate limit or quota exceeded"}.get(response.status, "generation failed")
            raise ImageError(f"HTTP {response.status} ({reason})")
        result = json.loads(response.read())
    except (OSError, HTTPException, ValueError) as exc:
        raise ImageError(f"request failed ({type(exc).__name__}), billing status unknown") from exc
    finally:
        connection.close()

    try:
        data = result["data"]
        if not isinstance(data, list) or len(data) != 1 or "error" in result:
            raise ImageError("expected one image")
        raw = base64.b64decode(data[0]["b64_json"], validate=True)
        with Image.open(BytesIO(raw), formats=("PNG", "JPEG", "WEBP")) as image:
            image.load()
            if image.format.lower() != body.get("output_format", "png"):
                # Some models choose their own raster encoding.
                if "output_format" in body:
                    raise ImageError("response did not match the requested format")
                output = BytesIO()
                image.save(output, format="PNG")
                return output.getvalue()
        return raw
    except (KeyError, TypeError, ValueError, OSError, Image.DecompressionBombError) as exc:
        raise ImageError("missing or invalid image data") from exc
