#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "openai>=2.32.0",
#     "python-dotenv>=1.0",
#     "Pillow>=12.0",
# ]
# ///
"""GPT Image 2, 2.5 and 2.6, plus selected OpenRouter text-to-image models.

Mirrors the two official endpoints from the OpenAI cookbook using the official
`openai` Python SDK:

    client.images.generate(...)   — text → image          (no  -i)
    client.images.edit(...)       — text + image(s) → image (with -i; mask via -m)

Common generation and editing parameters are exposed as flags. Reads OPENAI_API_KEY from
process env, then .env, then ~/.env without overriding existing env. Writes the
returned PNG/JPEG/WebP/GIF/SVG bytes to disk and prints the output path(s) on stdout.
Token usage (and SVG author usage) is reported on stderr.

Exit codes: 0 success, 1 API error, 2 bad args.

Examples:
    # Basic generate, auto filename, 1K square
    gpt-image -p "a cat astronaut on the moon"

    # Named output, portrait 2K, high quality
    gpt-image -p "Chinese tea poster" -f poster.png --size 2k --quality high

    # Edit existing image (colorize, restyle, translate text, etc.)
    gpt-image -p "colorize this manga page" -i page.jpg -f colored.png

    # Multi-reference edit (outfit transfer, pet + brand, etc.)
    gpt-image -p "77 × KFC collab poster" -i cat.png -i kfc_logo.png -f collab.png

    # Alpha-channel inpaint (mask opaque = keep, transparent = regenerate)
    gpt-image -p "replace sky with aurora" -i photo.jpg -m sky_mask.png -f aurora.png

    # Grid of 4, opaque background, webp
    gpt-image -p "isometric chair, minimalist" -n 4 --background opaque --format webp

    # Editable SVG (Image 2.6, generations only; a text model authors the vector file)
    gpt-image -p "flat vector fox mascot icon" --format svg -f fox.svg

    # Skill launcher (same implementation, installed skill-folder path)
    uv run "$SKILL_DIR/scripts/generate.py" -p "a cat astronaut on the moon"
"""
from __future__ import annotations

import argparse
import base64
import http.client
import json
import os
import re
import sys
import tempfile
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import APIError, OpenAI

if __package__:
    from . import openrouter
else:  # PEP 723 script entry point
    import openrouter


def _load_env_chain() -> None:
    """Resolve credentials and settings without overriding runtime-provided env.

    Order: process env → ./.env → ~/.env. Existing process env wins so
    hosted agents or explicit shell exports are not replaced by local files.
    """
    load_dotenv(Path.cwd() / ".env", override=False)
    load_dotenv(Path.home() / ".env", override=False)


SIZE_SHORTCUTS: dict[str, str] = {
    "1k": "1024x1024",
    "2k": "2048x2048",
    "4k": "3840x2160",
    "portrait": "1024x1536",
    "landscape": "1536x1024",
    "square": "1024x1024",
    "wide": "2048x1152",
    "tall": "2160x3840",
}

DEFAULT_MODEL = "gpt-image-2.6-flare"
OPENAI_MODELS = (DEFAULT_MODEL, "gpt-image-2.6-sunburst", "gpt-image-2.5-flare",
                 "gpt-image-2.5-sunburst", "gpt-image-2")
DEFAULT_SIZE = "1024x1024"
DEFAULT_MODERATION = "low"
# Text model that authors SVG output from the reference image. The API requires
# `svg.model` when SVG model selection is enabled for the account.
DEFAULT_SVG_MODEL = "gpt-6.1-sol"
SVG_EFFORTS = ["none", "minimal", "low", "medium", "high", "xhigh", "max"]


def slugify(text: str, max_len: int = 30) -> str:
    s = re.sub(r"[^\w\s-]", "", text.lower()).strip()
    s = re.sub(r"[-\s]+", "-", s)[:max_len]
    return s or "image"


def default_output_path(prompt: str, extension: str) -> Path:
    cwd = Path.cwd()
    target_dir = cwd / "fig" if (cwd / "fig").is_dir() else cwd
    stamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    return target_dir / f"{stamp}-{slugify(prompt)}.{extension}"


def resolve_size(value: str) -> str:
    return SIZE_SHORTCUTS.get(value.lower(), value)


def model_rejects_input_fidelity(model: str) -> bool:
    return re.fullmatch(r"gpt-image-2(?:-\d{4}-\d{2}-\d{2})?", model) is not None


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="gpt-image",
        description="Use GPT Image directly (OPENAI_API_KEY) or generate stills with OpenRouter (OPENROUTER_API_KEY).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Local animation: gpt-image animate --help (sprite sheet to GIF and HTML preview). "
               "Update every installation: gpt-image update --help.",
    )
    from importlib.metadata import PackageNotFoundError, version
    try:
        package_version = version("gpt-image-cli")
    except PackageNotFoundError:
        package_version = "uninstalled source"
    p.add_argument("--version", action="version", version=f"gpt-image-cli {package_version}")
    p.add_argument("-p", "--prompt", help="Text prompt / edit instruction.")
    p.add_argument("--list-models", action="store_true", help="List the built-in model choices offline and exit.")
    p.add_argument("--dry-run", action="store_true", help="Preview model and request settings without generating or saving images.")
    p.add_argument(
        "-f", "--file",
        help="Output path. Auto-generated as YYYY-MM-DD-HH-MM-SS-<slug>.<ext> if omitted "
             "(written to ./fig/ if that dir exists, else ./).",
    )
    p.add_argument(
        "-i", "--image", action="append", type=Path, default=None,
        help="Reference image path. Repeat flag for multi-reference edits. "
             "Presence of any -i switches endpoint to client.images.edit().",
    )
    p.add_argument(
        "-m", "--mask", type=Path, default=None,
        help="Alpha-channel PNG mask (opaque = preserved, transparent = regenerated). "
             "Edits endpoint only; requires -i.",
    )
    p.add_argument("--model", help=f"Default {DEFAULT_MODEL}. Overrides the GPT_IMAGE_MODEL environment variable. See --list-models.")
    p.add_argument("--aspect-ratio", choices=openrouter.RATIOS, help="OpenRouter only. Pair with a resolution tier such as --size 1k.")
    p.add_argument(
        "--size", default=None,
        help="Image size. Accepts literals (1024x1024, 1536x1024, 2048x2048, 3840x2160, "
             "model-supported WIDTHxHEIGHT) for OpenAI. OpenRouter accepts resolution tiers or shapes. Shortcuts: "
             "(1k, 2k, 4k, portrait, landscape, square, wide, tall). Default 1024x1024; GIF defaults to auto.",
    )
    p.add_argument(
        "--quality", choices=["auto", "low", "medium", "high", "xhigh", "max"],
        help="Rendering fidelity / budget knob. Default high; xhigh/max require GPT Image 2.5 or 2.6. "
             "Use low for cheap drafts, medium for normal exploration, high for final text-heavy or shipping-facing assets.",
    )
    p.add_argument("-n", "--n", type=int, default=1, help="Number of images to return. Default 1.")
    p.add_argument(
        "--background", default=None, choices=["auto", "opaque", "transparent"],
        help="`transparent` requires png or webp. Default API-side auto.",
    )
    p.add_argument(
        "--moderation", choices=["auto", "low"],
        help="Generations only. Default low. Use `auto` if you want the stricter API-side default.",
    )
    p.add_argument(
        "--input-fidelity", dest="input_fidelity", default=None, choices=["low", "high"],
        help="Edits only; omitted by default. Dropped for gpt-image-2; explicit 2.5/2.6 values are passed to the API (support unverified).",
    )
    p.add_argument(
        "--format", dest="output_format", default=None,
        choices=["png", "jpeg", "webp", "gif", "svg"],
        help="Output encoding. Default png; animated gif and svg require Image 2.6 access. "
             "svg is generations-only and n=1.",
    )
    p.add_argument(
        "--complexity", default=None, choices=["low", "medium", "high"],
        help="Image 2.6 only: planning effort, independent of --quality. API default high. "
             "For svg it controls the reference image.",
    )
    p.add_argument(
        "--svg-model", dest="svg_model", default=None,
        help=f"SVG author. Default {DEFAULT_SVG_MODEL}. Use auto to omit the svg object on projects without author selection.",
    )
    p.add_argument(
        "--svg-effort", dest="svg_effort", default=None, choices=SVG_EFFORTS,
        help="SVG only: reasoning effort for the SVG author. Omitted = author model default; "
             "supported values depend on the author model.",
    )
    p.add_argument("--frames", dest="frame_count", type=int, default=None,
                   help="GIF only: 2-16 frames. API default 9.")
    p.add_argument("--frame-duration", dest="frame_duration_ms", type=int, default=None,
                   help="GIF only: 20-2000 ms per frame, rounded by the API to 10 ms. API default 200.")
    p.add_argument(
        "--compression", dest="output_compression", type=int, default=None,
        help="0-100 compression level for jpeg/webp. Ignored for png.",
    )
    p.add_argument(
        "--user", default=None,
        help="Optional end-user identifier forwarded to OpenAI for abuse tracking.",
    )
    args = p.parse_args()
    if args.list_models:
        print("OpenAI (direct):")
        for model in OPENAI_MODELS:
            print(f"  {model}")
        print("OpenRouter (text to image):")
        for model, info in openrouter.MODELS.items():
            print(f"  {model}  ({info.name})")
        p.exit()
    if not args.prompt or not args.prompt.strip():
        p.error("a non-empty -p/--prompt is required")
    selected = (args.model if args.model is not None else os.environ.get("GPT_IMAGE_MODEL") or DEFAULT_MODEL).strip()
    args.model = openrouter.ALIASES.get(selected.casefold(), selected)
    if args.model in openrouter.MODELS:
        try:
            args.router_body = openrouter.payload(args)
        except ValueError as exc:
            p.error(str(exc))
        return args
    if args.aspect_ratio:
        p.error("--aspect-ratio is for OpenRouter models. Use --size for direct GPT Image calls.")
    if args.model not in OPENAI_MODELS and not re.fullmatch(
        r"gpt-image-(?:1(?:\.5|-mini)?|2|2\.5-(?:flare|sunburst))(?:-\d{4}-\d{2}-\d{2})?", args.model
    ):
        p.error("unknown model. Check --model or GPT_IMAGE_MODEL against --list-models.")
    args.quality = args.quality or "high"
    args.moderation = args.moderation or DEFAULT_MODERATION
    image25 = re.fullmatch(r"gpt-image-2\.5-(?:flare|sunburst)(?:-\d{4}-\d{2}-\d{2})?", args.model) is not None
    image26 = args.model in ("gpt-image-2.6-flare", "gpt-image-2.6-sunburst")
    gif = args.output_format == "gif"
    svg = args.output_format == "svg"
    if args.complexity is not None and not image26:
        p.error("--complexity requires a GPT Image 2.6 model")
    if svg:
        if not image26:
            p.error("--format svg requires a GPT Image 2.6 model")
        if args.image or args.mask:
            p.error("SVG output is generations-only; it does not support --image or --mask")
        if args.n != 1:
            p.error("SVG output requires --n 1")
        if args.output_compression is not None:
            p.error("SVG output does not support --compression")
        if args.file and Path(args.file).suffix.lower() != ".svg":
            p.error("SVG output requires a .svg output filename")
        if args.svg_model is None:
            args.svg_model = DEFAULT_SVG_MODEL
        if not args.svg_model.strip():
            p.error("--svg-model requires a model ID or auto")
        if args.svg_model == "auto" and args.svg_effort:
            p.error("--svg-effort requires an explicit SVG author, not auto")
    elif args.svg_model is not None or args.svg_effort is not None:
        p.error("--svg-model and --svg-effort require --format svg")
    if gif:
        if not image26:
            p.error("--format gif requires a GPT Image 2.6 model")
        if args.mask or args.output_compression is not None:
            p.error("GIF output does not support --mask or --compression")
        if args.frame_count is not None and not 2 <= args.frame_count <= 16:
            p.error("--frames must be between 2 and 16")
        if args.frame_duration_ms is not None and not 20 <= args.frame_duration_ms <= 2000:
            p.error("--frame-duration must be between 20 and 2000 milliseconds")
        if args.file and Path(args.file).suffix.lower() != ".gif":
            p.error("GIF output requires a .gif output filename")
    elif args.frame_count is not None or args.frame_duration_ms is not None:
        p.error("--frames and --frame-duration require --format gif")
    if args.size is None:
        args.size = "auto" if gif or svg else DEFAULT_SIZE
    if args.quality in ("xhigh", "max") and not (image25 or image26):
        p.error("--quality xhigh/max requires a GPT Image 2.5 or 2.6 Flare/Sunburst model")
    if args.background == "transparent" and args.output_format in ("jpeg", "gif"):
        p.error("--background transparent requires --format png or webp")
    if not 1 <= args.n <= 10:
        p.error("--n must be between 1 and 10")
    if args.output_compression is not None and not 0 <= args.output_compression <= 100:
        p.error("--compression must be between 0 and 100")
    if args.mask and not args.image:
        p.error("--mask requires --image (edits endpoint only)")
    size = resolve_size(args.size)
    if (image25 or image26 or model_rejects_input_fidelity(args.model)) and size != "auto":
        match = re.fullmatch(r"(\d+)x(\d+)", size)
        if not match:
            p.error("--size must be auto, a size shortcut, or WIDTHxHEIGHT")
        width, height = map(int, match.groups())
        if min(width, height) <= 0:
            p.error("--size dimensions must be positive")
        if gif and (width % 16 or height % 16):
            p.error("GIF frame dimensions must be multiples of 16")
        # The published custom-size limits name Image 2/2.5 only. Let the API
        # validate 2.6 limits rather than borrowing a sibling model's bounds.
        if not image26 and (max(width, height) > 3840
                or width % 16 or height % 16 or max(width, height) > 3 * min(width, height)
                or not 655360 <= width * height <= 8294400):
            p.error("--size requires 16px multiples, edges <=3840px, aspect ratio <=3:1, and 655360–8294400 pixels")
    return args


def _filter_none(d: dict[str, Any]) -> dict[str, Any]:
    """Drop keys whose value is None — SDK treats missing vs None differently."""
    return {k: v for k, v in d.items() if v is not None}


def _extra_body(args: argparse.Namespace) -> dict[str, Any] | None:
    # Keep compatibility with SDKs whose typed image methods predate the 2.6
    # GIF, SVG and complexity fields.
    svg = None
    if args.output_format == "svg" and args.svg_model != "auto":
        svg = {"model": args.svg_model}
        if args.svg_effort:
            svg["reasoning"] = {"effort": args.svg_effort}
    return _filter_none({"frame_count": args.frame_count,
                         "frame_duration_ms": args.frame_duration_ms,
                         "complexity": args.complexity,
                         "svg": svg}) or None


def call_generate(client: OpenAI, args: argparse.Namespace) -> Any:
    return client.images.generate(**_filter_none({
        "model": args.model,
        "prompt": args.prompt,
        "size": resolve_size(args.size),
        "quality": args.quality,
        "n": args.n,
        "background": args.background,
        "moderation": args.moderation,
        "output_format": args.output_format,
        "output_compression": args.output_compression if args.output_format in ("jpeg", "webp") else None,
        "user": args.user,
        "extra_body": _extra_body(args),
    }))


def call_edit(client: OpenAI, args: argparse.Namespace) -> Any:
    for p in args.image:
        if not p.is_file():
            print(f"error: --image not found: {p}", file=sys.stderr)
            sys.exit(2)
    if args.mask and not args.mask.is_file():
        print(f"error: --mask not found: {args.mask}", file=sys.stderr)
        sys.exit(2)

    input_fidelity = args.input_fidelity
    if input_fidelity and model_rejects_input_fidelity(args.model):
        print(
            "note: dropping --input-fidelity because gpt-image-2 rejects that parameter.",
            file=sys.stderr,
        )
        input_fidelity = None

    image_handles = [p.open("rb") for p in args.image]
    mask_handle = args.mask.open("rb") if args.mask else None
    try:
        return client.images.edit(**_filter_none({
            "model": args.model,
            "image": image_handles,
            "mask": mask_handle,
            "prompt": args.prompt,
            "size": resolve_size(args.size),
            "quality": args.quality,
            "n": args.n,
            "background": args.background,
            "input_fidelity": input_fidelity,
            "output_format": args.output_format,
            "output_compression": args.output_compression if args.output_format in ("jpeg", "webp") else None,
            "user": args.user,
            "extra_body": _extra_body(args),
        }))
    finally:
        for h in image_handles:
            h.close()
        if mask_handle:
            mask_handle.close()


def _response_bytes(item: Any, index: int) -> bytes:
    b64 = getattr(item, "b64_json", None)
    url = getattr(item, "url", None)
    if b64:
        try:
            raw = base64.b64decode("".join(b64.split()), validate=True)
        except ValueError as exc:
            raise ValueError(f"response item {index} has invalid base64") from exc
    elif url:
        try:
            with urllib.request.urlopen(url, timeout=300) as response:  # noqa: S310
                raw = response.read()
        except (OSError, http.client.HTTPException, ValueError) as exc:
            # Download URLs may include signed query parameters.
            raise ValueError(f"could not download response item {index} ({type(exc).__name__})") from exc
    else:
        raise ValueError(f"response item {index} has neither b64_json nor url")
    if not raw:
        raise ValueError(f"response item {index} is empty")
    return raw


def write_outputs(data: list[Any], out_path: Path, n: int) -> list[Path]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    targets = [
        out_path if n == 1 else out_path.with_name(f"{out_path.stem}_{i}{out_path.suffix}")
        for i in range(len(data))
    ]
    if n == 1 and len(data) > 1:
        raise ValueError("received multiple images for a single output path")

    # Stage on the destination filesystem. A bad later response must not
    # destroy earlier outputs, nor require keeping all decoded images in RAM.
    with tempfile.TemporaryDirectory(dir=out_path.parent) as directory:
        staged = [Path(directory) / str(i) for i in range(len(data))]
        for i, (item, path) in enumerate(zip(data, staged)):
            path.write_bytes(_response_bytes(item, i))
        for path, target in zip(staged, targets):
            path.replace(target)
    return targets


def _usage_dict(value: Any) -> dict[str, Any] | None:
    if value is None:
        return None
    if hasattr(value, "model_dump"):
        return value.model_dump(exclude_none=True)
    return value if isinstance(value, dict) else None


def report_usage(result: Any) -> None:
    """Print token usage to stderr so callers can price the request."""
    usage = _usage_dict(getattr(result, "usage", None))
    if usage:
        details = usage.get("output_tokens_details") or {}
        print(f"usage: input {usage.get('input_tokens')} tok, "
              f"output {details.get('image_tokens', usage.get('output_tokens'))} image tok", file=sys.stderr)
    svg_usage = _usage_dict(getattr(result, "svg_usage", None))
    if svg_usage:
        print(f"svg author: {svg_usage.get('model')} input {svg_usage.get('input_tokens')} tok, "
              f"output {svg_usage.get('output_tokens')} tok "
              f"(reasoning {svg_usage.get('reasoning_tokens', 0)})", file=sys.stderr)


def main() -> int:
    if sys.argv[1:2] == ["animate"]:
        if __package__:
            from .animation import main as animate_main
        else:  # Also support running this PEP 723 script directly.
            from animation import main as animate_main
        return animate_main(sys.argv[2:])
    if sys.argv[1:2] == ["update"]:
        if __package__:
            from .updater import main as update_main
        else:
            from updater import main as update_main
        return update_main(sys.argv[2:])
    args = parse_args()

    if args.dry_run:
        if args.model in openrouter.MODELS:
            settings = {k: v for k, v in args.router_body.items() if k not in ("prompt", "provider", "response_format")}
            channel = "openrouter"
        else:
            settings = _filter_none({
                "model": args.model, "size": resolve_size(args.size), "quality": args.quality,
                "output_format": args.output_format or "png", "background": args.background, "n": args.n,
                "frame_count": args.frame_count, "frame_duration_ms": args.frame_duration_ms,
                "complexity": args.complexity, "svg_model": args.svg_model, "svg_effort": args.svg_effort,
            })
            channel = "openai"
        print(json.dumps({"channel": channel, "operation": "edit" if args.image else "generate", **settings}))
        return 0

    _load_env_chain()
    ext = args.output_format or "png"
    out_path = Path(args.file).expanduser().resolve() if args.file else default_output_path(args.prompt, ext)
    if args.model in openrouter.MODELS:
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            print("error: OPENROUTER_API_KEY not set for the selected OpenRouter model.", file=sys.stderr)
            return 2
        try:
            raw = openrouter.generate(args.router_body, key)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(raw)
        except (openrouter.ImageError, OSError) as exc:
            print(f"error: OpenRouter {args.model}: {exc}", file=sys.stderr)
            return 1
        print(out_path)
        return 0

    if not os.environ.get("OPENAI_API_KEY"):
        print(
            "error: OPENAI_API_KEY not set. Add it to env / .env / ~/.env, or use your host agent's native image tool.",
            file=sys.stderr,
        )
        return 2

    client = OpenAI(max_retries=0)  # No hidden retries of potentially billable generation requests.

    try:
        result = call_edit(client, args) if args.image else call_generate(client, args)
    except APIError as e:
        status = getattr(e, "status_code", None)
        detail = f"HTTP {status}" if status else type(e).__name__
        print(f"error: OpenAI {args.model}: {detail} ({type(e).__name__})", file=sys.stderr)
        return 1

    data = result.data or []
    if not data:
        print("error: no image data in OpenAI response", file=sys.stderr)
        return 1

    try:
        paths = write_outputs(data, out_path, args.n)
    except (ValueError, OSError) as exc:
        print(f"error: saving OpenAI images: {exc}", file=sys.stderr)
        return 1
    for p in paths:
        print(p)
    report_usage(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
