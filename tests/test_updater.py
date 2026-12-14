"""`gpt-image update` contracts: find only this project's installs and run only their updaters."""
import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from gpt_image_cli import updater
from gpt_image_cli.updater import PLUGIN, detect, main


def done(stdout="", code=0):
    return subprocess.CompletedProcess([], code, stdout=stdout, stderr="")


def fake_capture(cmd):
    if cmd[:3] == ["claude", "plugin", "list"]:
        return done(json.dumps([
            {"id": "other@market", "scope": "user", "version": "1"},
            {"id": PLUGIN, "scope": "project", "version": "0.3.0"},
        ]))
    if cmd[:3] == ["uv", "tool", "list"]:
        return done("arxiv-to-prompt v0.14.1\n- arxiv-to-prompt\ngpt-image-cli v0.3.0\n- gpt-image\n")
    raise AssertionError(cmd)


class DetectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.home, self.cwd = root / "home", root / "project"
        (self.home / ".agents").mkdir(parents=True)
        (self.home / ".codex").mkdir()
        self.cwd.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, path, data):
        path.write_text(data if isinstance(data, str) else json.dumps(data))

    def test_finds_each_install_and_ignores_unrelated_skills(self):
        self.write(self.home / ".codex" / "config.toml", f'[plugins."{PLUGIN}"]\nenabled = true\n')
        self.write(self.home / ".agents" / ".skill-lock.json", {"skills": {
            "gpt-image": {"source": "wuyoscar/gpt_image_2_skill"},
            "find-skills": {"source": "vercel-labs/skills"},
        }})
        self.write(self.cwd / "skills-lock.json", {"skills": {
            "gpt-image": {"source": "wuyoscar/GPT-Image2-Skill"},
            "get-prompt-from-image": {"source": "wuyoscar/GPT-Image2-Skill.git"},
            "lookalike": {"source": "someone/gpt-image"},
        }})
        found = detect(which=lambda name: f"/bin/{name}", capture=fake_capture, home=self.home, cwd=self.cwd)
        self.assertEqual([(i.kind, i.scope) for i in found], [
            ("claude-plugin", "project"), ("codex-plugin", "user"),
            ("skills", "project"), ("skills", "global"), ("uv-tool", "user"),
        ])
        self.assertEqual(found[0].commands, [["claude", "plugin", "update", PLUGIN, "--scope", "project"]])
        self.assertEqual(found[2].commands[0][4:], ["gpt-image", "get-prompt-from-image", "--project", "--yes"])
        self.assertEqual(found[3].commands[0][4:], ["gpt-image", "--global", "--yes"])
        self.assertEqual(found[-1].commands, [["uv", "tool", "upgrade", "gpt-image-cli"]])

    def test_missing_tools_and_foreign_skills_find_nothing(self):
        self.write(self.cwd / "skills-lock.json", {"skills": {"gpt-image": {"source": "someone/fork"}}})
        self.write(self.home / ".codex" / "config.toml", "not = [valid")
        found = detect(which=lambda name: None if name in ("claude", "uv") else "/bin/" + name,
                       capture=fake_capture, home=self.home, cwd=self.cwd)
        self.assertEqual(found, [])


class MainTests(unittest.TestCase):
    def installs(self):
        return [updater.Install("claude-plugin", "user", [["claude", "plugin", "update", PLUGIN]]),
                updater.Install("uv-tool", "user", [["uv", "tool", "upgrade", "gpt-image-cli"]])]

    def test_dry_run_runs_nothing(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["--dry-run", "--json"], detector=self.installs,
                        runner=lambda cmd: self.fail(f"ran {cmd}"))
        body = json.loads(out.getvalue())
        self.assertEqual(code, 0)
        self.assertTrue(body["ok"] and body["dry_run"])
        self.assertEqual([i["status"] for i in body["installs"]], ["pending", "pending"])

    def test_failure_is_reported_and_other_installs_still_update(self):
        ran = []

        def runner(cmd):
            ran.append(cmd[0])
            return done(code=1 if cmd[0] == "claude" else 0)

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main([], detector=self.installs, runner=runner)
        self.assertEqual(code, 1)
        self.assertEqual(ran, ["claude", "uv"])
        self.assertIn("failed: claude-plugin", out.getvalue())
        self.assertIn("updated: uv-tool", out.getvalue())

    def test_nothing_installed_points_to_guide(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(main([], detector=list), 0)
        self.assertIn("docs/install.md", out.getvalue())


if __name__ == "__main__":
    unittest.main()
