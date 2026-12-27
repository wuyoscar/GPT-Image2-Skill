# Changelog

## v0.5.0 — 2026-12-28

- Add `gpt-image update` ([#40](https://github.com/wuyoscar/GPT-Image2-Skill/pull/40)). It finds the Claude Code plugin, Codex plugin, `npx skills` and uv installs of this project and updates each with its own updater. Preview with `--dry-run`, or use `--json` for agents. The install docs are now organized by agent.
- Extend `get-prompt-from-image` ([#37](https://github.com/wuyoscar/GPT-Image2-Skill/pull/37) by @LunarXuan): borrow only the style or composition of a reference, give several references different roles, or revise just the part of a prompt that caused a mismatch.
- Fix direct OpenAI batches with a bad image ([#45](https://github.com/wuyoscar/GPT-Image2-Skill/pull/45)). Every image is now decoded or downloaded before any file is written. Malformed or empty data and failed downloads exit with an error and leave existing files unchanged; previously they could replace earlier outputs or save an empty file as a success. Thanks to @mpfaffenberger for reporting [#43](https://github.com/wuyoscar/GPT-Image2-Skill/issues/43) with an offline reproduction and for proposing a fix in [#44](https://github.com/wuyoscar/GPT-Image2-Skill/pull/44).
- Rewrite the English and Chinese READMEs in plainer language ([#41](https://github.com/wuyoscar/GPT-Image2-Skill/pull/41)) and link code2fig from the research figure guides ([#39](https://github.com/wuyoscar/GPT-Image2-Skill/pull/39)).
- Skip the CLI checks for changes that only touch Markdown or `docs/` ([#42](https://github.com/wuyoscar/GPT-Image2-Skill/pull/42)).

## v0.4.0 — 2026-12-13

- Let the agent borrow a gallery style for a new subject on any supported model. The 31 categories now include 191 examples, up from 171. The two mixed-media examples use the built-in Codex tool. See the [December run notes](docs/december-samples.md) for the other 18 prompts and their results.
- Include [#36](https://github.com/wuyoscar/GPT-Image2-Skill/pull/36) by @myWsq for direct Image 2.6 SVG generation, complexity and usage reporting. Add `--svg-model auto` for projects without author selection and an [editable example](docs/assets/lighthouse.svg).
- Keep direct GPT Image generation, editing and GIFs. Add OpenRouter text-to-image for Nano Banana 3, Seedream 5.5, FLUX 3.1 Image, Qwen Image 3 Pro and MiniMax H3 Image.
- Select a model per request or export `GPT_IMAGE_MODEL` for a personal default. With neither set, generation still uses GPT Image 2.6 Flare through OpenAI. Check the route offline with `--dry-run` or list choices with `--list-models`.
- Repair the community image links and synchronize the bilingual showcases.

## v0.3.0 — 2026-11-09

- Default generation and editing to GPT Image 2.6 Flare while preserving explicit Image 2 and 2.5 models.
- Add native GIF generation/edit flags and a local `gpt-image animate` tool for sprite-sheet slicing, GIF assembly and an offline HTML player.
- Add an interactive illustration website, animation examples, and community-inspired 2.6 prompts. The atlas now has 171 entries; older examples and original PNGs remain available.
- Add portable and Codex plugin manifests, source-specific update commands, an agent-readable install/update guide, and `gpt-image --version`.
- Refresh both README layouts and prose while preserving the long gallery and 2.5 showcase.
- Run offline tests, CLI smoke checks and package builds in GitHub Actions on Python 3.11 and 3.13.

- Clarified the GPT Image skill as a gallery-first, CLI-first agent runbook: analyze user prompts, search Reference Gallery/craft files, confer when useful, then invoke the packaged CLI.
- Added safer install and API-key guidance: check existing CLI/skill state first, avoid blind reinstall/overwrite, keep global/shared installs opt-in, and never write secrets unless explicitly requested.
- Updated cross-agent installation wording for Codex, OpenClaw, Claude Code, and manual skill runtimes.

## v0.2.0 — 2026-04-25

This release collects the recent documentation, gallery, skill, and discoverability updates after the initial public release.

### Highlights

- **Full split Reference Gallery Atlas** — expanded the skill references into category-level `gallery-*.md` files so agents can load the relevant prompt slice without filling the context window.
- **README selected showcase refresh** — compacted the README into representative visual panels while keeping the full 162-prompt catalog in the Reference Gallery.
- **New and reorganized gallery material** — added/updated examples for research paper figures, scientific education, screen photography, gaming HUDs, events maps, beauty/lifestyle, cinematic references, and more.
- **Codex installation clarity** — clarified that `$skill-installer` is a built-in Codex skill-management helper and added a manual Codex fallback path.
- **Bilingual README navigation** — added visible English / 中文 switching near the README top.
- **SEO and discovery polish** — added natural search terms, expanded package/plugin keywords, GitHub topics, and Star History.

### Merged PRs

- #1 — Sync the full prompt gallery into the skill reference atlas
- #3 — Polish README showcase and sync split gallery atlas
- #4 — Add README language switch
- #5 — Clarify Codex skill installation
- #6 — Improve README SEO and add star history
