"""`gpt-image update`: find every installation of this project and update each with its own updater.

The CLI, the Claude Code plugin, the Codex plugin and copies made by the `skills`
installer are separate installs. This module detects which of them exist on this
machine (and in the current project) and runs only the matching update commands.
It never calls an image API and never reads API keys.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tomllib
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable

PLUGIN = "gpt-image@wuyoscar-skills"
MARKETPLACE = "wuyoscar-skills"
SKILLS = ("gpt-image", "get-prompt-from-image")
UV_PACKAGE = "gpt-image-cli"
# Lock files store the source as typed at install time; both repo names resolve to this project.
REPO_SOURCES = ("wuyoscar/gpt-image2-skill", "wuyoscar/gpt_image_2_skill")
INSTALL_GUIDE = "https://raw.githubusercontent.com/wuyoscar/GPT-Image2-Skill/main/docs/install.md"

Runner = Callable[[list[str]], subprocess.CompletedProcess]


@dataclass
class Install:
    kind: str
    scope: str
    commands: list[list[str]]
    detail: str = ""
    status: str = "pending"
    errors: list[str] = field(default_factory=list)


def _capture(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=60)


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def find_claude_plugin(which: Callable[[str], str | None], capture: Runner) -> list[Install]:
    if not which("claude"):
        return []
    try:
        result = capture(["claude", "plugin", "list", "--json"])
        entries = json.loads(result.stdout) if result.returncode == 0 else []
    except (OSError, ValueError, subprocess.SubprocessError):
        return []
    found = []
    for entry in entries if isinstance(entries, list) else []:
        if isinstance(entry, dict) and entry.get("id") == PLUGIN:
            scope = str(entry.get("scope") or "user")
            found.append(Install("claude-plugin", scope,
                                 [["claude", "plugin", "update", PLUGIN, "--scope", scope]],
                                 detail=f"version {entry.get('version', '?')}"))
    return found


def find_codex_plugin(which: Callable[[str], str | None], codex_home: Path) -> list[Install]:
    if not which("codex"):
        return []
    try:
        config = tomllib.loads((codex_home / "config.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return []
    if PLUGIN not in (config.get("plugins") or {}):
        return []
    return [Install("codex-plugin", "user", [
        ["codex", "plugin", "marketplace", "upgrade", MARKETPLACE],
        ["codex", "plugin", "add", PLUGIN],
    ])]


def _our_skills(lock: dict) -> list[str]:
    skills = lock.get("skills") or {}
    return [name for name in SKILLS
            if isinstance(skills.get(name), dict)
            and str(skills[name].get("source", "")).lower().removesuffix(".git") in REPO_SOURCES]


def find_skills_installs(which: Callable[[str], str | None], home: Path, cwd: Path) -> list[Install]:
    if not which("npx"):
        return []
    found = []
    for scope, lock_path in (("project", cwd / "skills-lock.json"), ("global", home / ".agents" / ".skill-lock.json")):
        names = _our_skills(_read_json(lock_path))
        if names:
            found.append(Install("skills", scope,
                                 [["npx", "--yes", "skills@latest", "update", *names, f"--{scope}", "--yes"]],
                                 detail=", ".join(names)))
    return found


def find_uv_tool(which: Callable[[str], str | None], capture: Runner) -> list[Install]:
    if not which("uv"):
        return []
    try:
        result = capture(["uv", "tool", "list"])
    except (OSError, subprocess.SubprocessError):
        return []
    for line in result.stdout.splitlines() if result.returncode == 0 else []:
        parts = line.split()
        if parts[:1] == [UV_PACKAGE]:
            return [Install("uv-tool", "user", [["uv", "tool", "upgrade", UV_PACKAGE]],
                            detail=" ".join(parts[1:2]))]
    return []


def detect(which=shutil.which, capture: Runner = _capture,
           home: Path | None = None, cwd: Path | None = None) -> list[Install]:
    home = home or Path.home()
    cwd = cwd or Path.cwd()
    codex_home = Path(os.environ.get("CODEX_HOME") or home / ".codex")
    # The uv tool goes last: it may replace the executable that is running this update.
    return [*find_claude_plugin(which, capture), *find_codex_plugin(which, codex_home),
            *find_skills_installs(which, home, cwd), *find_uv_tool(which, capture)]


def run_updates(installs: list[Install], run: Runner) -> None:
    for install in installs:
        install.status = "updated"
        for cmd in install.commands:
            try:
                result = run(cmd)
            except (OSError, subprocess.SubprocessError) as exc:
                install.status, message = "failed", f"{cmd[0]}: {exc}"
            else:
                if result.returncode == 0:
                    continue
                install.status, message = "failed", f"`{' '.join(cmd)}` exited {result.returncode}"
            install.errors.append(message)
            break


def _stream(cmd: list[str]) -> subprocess.CompletedProcess:
    # Child output goes to stderr so stdout stays a clean summary (or one JSON object).
    return subprocess.run(cmd, stdout=sys.stderr, stderr=sys.stderr, timeout=600)


NEXT_STEPS = [
    "Start a new agent session (or run /reload-plugins in Claude Code) so updated skill files load.",
    "Check the CLI with `gpt-image --version`.",
]


def main(argv: list[str] | None = None, *, detector=detect, runner: Runner = _stream) -> int:
    parser = argparse.ArgumentParser(
        prog="gpt-image update",
        description="Update every installation of GPT Image Skill found on this machine and in the "
                    "current project: Claude Code plugin, Codex plugin, skills installed by "
                    "`npx skills`, and the uv-installed CLI. Unrelated plugins and skills are untouched.",
    )
    parser.add_argument("--dry-run", action="store_true", help="List what would be updated without running anything.")
    parser.add_argument("--json", action="store_true", help="Print one JSON object on stdout.")
    args = parser.parse_args(argv)

    installs = detector()
    if not args.dry_run:
        run_updates(installs, runner)
    ok = all(i.status != "failed" for i in installs)

    if args.json:
        print(json.dumps({"ok": ok, "dry_run": args.dry_run, "installs": [asdict(i) for i in installs],
                          "next_steps": NEXT_STEPS if installs else [], "install_guide": INSTALL_GUIDE}))
        return 0 if ok else 1

    if not installs:
        print("No managed installation found (Claude/Codex plugin, `npx skills`, or uv tool).")
        print(f"Hand-copied or linked skills are left alone. To install, see {INSTALL_GUIDE}")
        return 0
    for i in installs:
        label = f"{i.kind} ({i.scope})" + (f" {i.detail}" if i.detail else "")
        state = "would run" if args.dry_run else i.status
        print(f"{state}: {label}")
        for cmd in i.commands:
            print(f"    {' '.join(cmd)}")
        for err in i.errors:
            print(f"    error: {err}")
    if not args.dry_run:
        for step in NEXT_STEPS:
            print(f"next: {step}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
