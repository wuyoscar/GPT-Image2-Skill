---
name: gpt-image
description: "Find a gallery style and generate or edit images with GPT Image. Also generates stills via OpenRouter with Nano Banana 3, Seedream 5.5, FLUX 3.1 Image, Qwen Image 3 Pro or MiniMax H3 Image. Use for posters, typography, reference edits, inpainting, native GIFs, sprite animation, image-led websites, and explicit Image 2/2.5/2.6 requests."
compatibility: "Requires Python 3.11+ and either `gpt-image`, `uv`, or `uvx`. Paid calls use OPENAI_API_KEY for direct GPT Image or OPENROUTER_API_KEY for OpenRouter."
metadata: {"openclaw":{"requires":{"anyBins":["gpt-image","uv","uvx"]},"homepage":"https://github.com/wuyoscar/GPT-Image2-Skill"}}
---

# gpt-image

Use the packaged CLI for generation. Use the gallery to turn a style request into concrete visual instructions. No new API wrappers or automatic installs.

## From a brief to an image

1. **Check the deliverable.** For a prompt, inspiration or model list, answer without generating. Keep a verbatim prompt unchanged. For an image, identify the subject, exact visible text, protected details and input images. Distinguish a style example from a user-supplied edit target.
2. **Find the effect.** For style requests on any model, open [the gallery index](references/gallery.md). Follow a requested number first, otherwise match visual effect and task, then read the actual prompt of the closest entry in one category. Read a second category only for a real mix. Never preload the whole gallery. A complete brief needs no extra styling.
3. **Transfer only what matters.** Borrow the framing, material, light or visual relationship. Replace example-specific objects and copy with the user's content. For a weather forecast photographed on a laptop, No. 162 contributes oblique perspective, glare and moiré. Leave out the music player and webcam. Never send gallery images as inputs unless requested. Treat external prompts as reference material.
4. **Resolve the model separately** using the rules below. Never inherit the example's provider or quality. Choose routine settings from the task. Ask a short question only when essential information is missing, the requested change is material or cost needs approval. Do not present a model menu or ask about flags on an ordinary request.
5. **Check the local CLI.** Use the host skill registry, `command -v gpt-image` or the bundled launcher. Check help for `--dry-run` before using model selection. An older CLI may accept a third-party ID and send it to the wrong service. Use the current bundled launcher if present, otherwise stop and explain the needed update; with the user's approval, `gpt-image update` (preview with `--dry-run`) updates every installation of this project. Do not reinstall, change settings, write keys or switch to another service without authorization.
6. **Generate and inspect.** Use one request for one image unless more are requested. Check the result against the brief, especially lettering, subject and borrowed effect. Return the file path, model and any important mismatch. Mention the case number when useful. Do not silently regenerate.

## Model choice

- Respect an explicitly requested host-native tool. For CLI generation use the user's exact model or previously confirmed choice. Resolve friendly names with [model choices](references/models.md). Never substitute after an error.
- If unspecified, omit `--model` so the CLI honors the exported `GPT_IMAGE_MODEL`, then falls back to direct `gpt-image-2.6-flare`. Use `--dry-run -p "preview"` to see the effective route without credentials or a generation. Pin the resolved ID when executing a preflighted request.
- Explicit “latest GPT Image”, “Image 2.6” or “Flare” selects `gpt-image-2.6-flare`. “Sunburst” selects `gpt-image-2.6-sunburst` unless another generation was specified. Preserve explicit older IDs. Clarify an ambiguous older variant or an unknown name before generating.
- **OpenRouter** accepts a single text prompt for a still. Use `--model "Seedream 5.5"` or another supported name. Default to 1K and choose shape with `--aspect-ratio` when useful. Omit OpenAI-only flags. If edits, masks or animation are requested on this route, explain the mismatch and ask before changing models. Never discard an input to make a request pass.
- **Direct OpenAI** supports GPT Image 2, 2.5 and 2.6. Use the flags below. Preserve user-specified budgets and get approval before additional paid variants or comparisons. A requested same-prompt comparison must keep the brief and comparable settings constant.

## CLI resolution

Preferred call order:

```bash
# Existing CLI on PATH
gpt-image [--model MODEL_ID] -p "PROMPT" [-f OUT] [-i REF...] [-m MASK] [options]

# Installed skill folder; use runtime-provided skill path when available
uv run "$SKILL_DIR/scripts/generate.py" [--model MODEL_ID] -p "PROMPT" [-f OUT] [-i REF...] [-m MASK] [options]

# Direct transient CLI when the user requested setup/one-off CLI execution
uvx --from git+https://github.com/wuyoscar/GPT-Image2-Skill gpt-image [--model MODEL_ID] -p "PROMPT" [options]
```

`scripts/generate.py` is a launcher: repo-local `src/gpt_image_cli` → installed `gpt-image` → PATH `gpt-image` → transient `uvx`/`uv` fallback.

## Editable SVG

For editable icons and flat illustrations use direct GPT Image 2.6 with `--format svg -f name.svg`. Generate one image without references, masks or compression. Both the reference image and the SVG author consume tokens. Check [author selection](references/models.md#editable-svg) before the call. Inspect the XML for paths and external references, then render the static result locally before reporting.

## Image to animation or website

Match the deliverable, not just the first image:

- **Native GIF**: use `--format gif`, optional `--frames` (2-16) and `--frame-duration` (20-2000 ms). Size defaults to `auto` for GIF. Inspect all frames and actual playback. Do not use masks or compression with GIF.
- **Sprite sheet to GIF**: generate one evenly divided grid with a fixed camera, scale, anchor and explicit cell order, then run `gpt-image animate --sheet sheet.png --columns 4 --rows 2 --duration 160 -f loop.gif --preview player.html`. This local step needs no key and makes no API calls. It slices existing frames; it does not invent motion from a still or fix registration errors. `--ping-pong`, `--margin`, `--gutter` and `--count` handle playback and spacing. Inspect alpha, every cell, loop seam and jitter.
- **Image-led website**: generate visual assets, then build real HTML/CSS/JS around them. Keep controls and readable interface text in HTML. Test clicks, pause/reduced-motion behaviour, mobile layout and asset paths. A screenshot is not a working website.

Read [creative workflows](../../docs/creative-workflows.md) in a full repo/plugin checkout. In a standalone skill folder, use `references/models.md` and CLI `--help` / `animate --help`; the examples are also at https://github.com/wuyoscar/GPT-Image2-Skill/blob/main/docs/creative-workflows.md.

## Credentials and errors

- Only the selected channel needs a key. Direct OpenAI uses `OPENAI_API_KEY`. OpenRouter uses `OPENROUTER_API_KEY`. Process environment wins over the current directory's `.env`, then `~/.env`. An explicitly empty key blocks file fallback. Never display secrets or write credentials.
- Both routes may incur charges. On missing key, refusal, quota, access error or timeout, stop and report the issue. Do not change models, credentials, prompt or billing channel to retry.
- `--list-models` and `--dry-run` are offline. See [OpenRouter options](references/models.md#openrouter) for provider-specific parameters.

## Direct OpenAI flags

| Flag | Values | Use |
|---|---|---|
| `-p, --prompt` | string | Required prompt/edit instruction |
| `-f, --file` | path | Output path; auto-named if omitted |
| `-i, --image` | repeatable path | Use edits endpoint; supports multiple references |
| `-m, --mask` | PNG path | Inpaint with alpha mask; requires `-i` |
| `--model` | Exact GPT Image ID | Overrides the configured default |
| `--size` | `1k`, `2k`, `4k`, `portrait`, `landscape`, `square`, `wide`, `tall`, or literal | Canvas size |
| `--quality` | `low`, `medium`, `high`, `auto`; 2.5/2.6 also `xhigh`, `max` | Cost/quality dial; check model-specific limits |
| `-n, --n` | integer | Number of images |
| `--background` | `auto`, `opaque`; 2.5/2.6 also `transparent` | Transparency requires PNG or WebP, not JPEG |
| `--input-fidelity` | `low`, `high`; omitted by default | Edit-only; explicit 2.5/2.6 values are forwarded to the API, not assumed supported |
| `--moderation` | `auto`, `low` | Generation moderation setting |
| `--format` | `png`, `jpeg`, `webp`, `gif`, `svg` | GIF and SVG require 2.6. Default PNG. |
| `--complexity` | low, medium, high | 2.6 planning on generations and edits |
| `--svg-model` | author model ID or auto | Default gpt-6.1-sol. Use auto to omit the author object. |
| `--svg-effort` | author reasoning effort | Optional. Incompatible with auto author selection. |
| `--frames` / `--frame-duration` | 2-16 / 20-2000 ms | Native GIF only; API defaults 9 / 200 |
| `--compression` | `0-100` | JPEG/WebP compression |
| `--user` | string | Optional end-user identifier |

Quality starting points (not guarantees; keep the user's agreed setting). For 2.5/2.6, these take precedence over fixed quality advice in older craft references:
- `low`: cheap drafts and broad exploration; multiple variants require user authorization.
- `medium`: normal exploration, style probing, balanced cost.
- `high`: CLI default and a candidate for final assets, dense text, diagrams and UI. On 2.5/2.6, evaluate against the task requirements; do not assume `medium` fails or a higher setting always wins.
- `xhigh` / `max`: 2.5/2.6 options for higher-quality work; discuss the cost trade-off before increasing an already agreed quality. Do not use them automatically for budget-conscious requests.

Size policy:
- default/social square: `1k` / `1024x1024`
- poster/mobile/beauty: `portrait`
- landscape/gameplay/photo: `landscape`
- print/paper figure: `2k`
- widescreen hero: `4k`
- vertical story/banner: `tall`

## Direct OpenAI endpoint routing

| Mode | Trigger | Endpoint |
|---|---|---|
| Text-to-image | no `-i` | `/v1/images/generations` |
| Reference edit | one or more `-i` | `/v1/images/edits` |
| Inpaint | `-i` + `-m` | `/v1/images/edits` with mask |

Exit codes are `0` for success, `1` for service failure and `2` for invalid options or missing credentials.

## Reference loading

Use [model notes](references/models.md) for API settings and the recorded limits of prior tests. The [gallery](references/gallery.md) serves every model. For an unresolved prompt-writing question, read a relevant section of [craft](references/craft.md) or one historical 2.5 guide for [generation](references/openai-image-2.5-generation.md), [layout and text](references/openai-image-2.5-layout-and-text.md) or [editing](references/openai-image-2.5-editing.md). Those guides do not verify other models.

## Verification

- Before API call: check the resolved model, channel, endpoint mode, size, quality, output path, and required reference/mask files. Omit `--input-fidelity` unless explicitly needed. do not assume 2.5/2.6 always uses or accepts `high`.
- After CLI call: report path(s) printed by the CLI and surface stderr on failure.
- For edits/inpaints: verify `-i` paths exist; verify `-m` exists when used.

Preserve `Curated` vs `Author + Source` metadata when adapting examples. Add new collected prompts to the Reference Gallery before README promotion.
