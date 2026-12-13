"""Exercise both CLI routes without network access, account settings or real keys."""
import base64
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

from gpt_image_cli import cli, openrouter


def response(fmt="PNG"):
    out = io.BytesIO()
    Image.new("RGB", (4, 3), "orange").save(out, fmt)
    return json.dumps({"data": [{"b64_json": base64.b64encode(out.getvalue()).decode()}]}).encode()


class ModelSelectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.path = Path(self.tmp) / "image.png"
        self.env = self.enterContext(patch.dict(os.environ, {}, clear=True))
        self.load = self.enterContext(patch.object(cli, "_load_env_chain"))
        self.direct = self.enterContext(patch.object(cli, "OpenAI", side_effect=AssertionError("unexpected OpenAI call")))
        self.connect = self.enterContext(patch.object(openrouter, "HTTPSConnection"))
        self.connection = self.connect.return_value
        self.reply = self.connection.getresponse.return_value
        self.reply.status = 200
        self.reply.read.return_value = response()

    def invoke(self, *flags, expected=0):
        out, err = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", ["gpt-image", *flags]), redirect_stdout(out), redirect_stderr(err):
            try:
                code = cli.main()
            except SystemExit as exc:
                code = exc.code
        self.assertEqual(code, expected, err.getvalue())
        if expected:
            self.assertFalse(out.getvalue())
        self.assertNotIn("secret", out.getvalue() + err.getvalue())
        return err.getvalue() if expected else out.getvalue()

    def preview(self, *flags):
        return json.loads(self.invoke("--dry-run", "-p", "secret prompt", "-f", str(self.path), *flags))

    def test_precedence_and_no_side_effects(self):
        self.assertEqual(self.preview()["model"], "gpt-image-2.6-flare")
        self.env["OPENROUTER_API_KEY"] = "secret-router"
        self.assertEqual(self.preview()["channel"], "openai")
        self.env["GPT_IMAGE_MODEL"] = "bytedance-seed/seedream-5-5"
        self.assertEqual(self.preview()["channel"], "openrouter")
        self.assertEqual(self.preview("--model", "gpt-image-2")["model"], "gpt-image-2")
        self.assertEqual(self.preview("--model", "FLUX 3.1")["model"], "black-forest-labs/flux-3-1-image")
        self.env["GPT_IMAGE_MODEL"] = "unknown"
        self.assertIn("unknown model", self.invoke("-p", "x", "--dry-run", expected=2))
        self.assertEqual(self.preview("--model", "gpt-image-2.5-flare")["channel"], "openai")
        self.assertFalse(self.path.exists())
        self.load.assert_not_called()
        self.connect.assert_not_called()

    def test_menu_and_names(self):
        listing = self.invoke("--list-models")
        for model in cli.OPENAI_MODELS:
            self.assertIn(model, listing)
        for model, info in openrouter.MODELS.items():
            self.assertIn(model, listing)
            self.assertEqual(self.preview("--model", info.name.lower())["model"], model)
        self.connect.assert_not_called()

    def test_five_router_requests_use_only_their_own_key_and_fields(self):
        self.env.update(OPENAI_API_KEY="secret-direct", OPENROUTER_API_KEY="secret-router")
        for model, info in openrouter.MODELS.items():
            with self.subTest(model=model):
                self.connect.reset_mock()
                result = self.invoke("--model", model, "-p", "电车", "--size", "portrait", "-f", str(self.path))
                self.assertEqual(result.strip(), str(self.path.resolve()))
                self.connect.assert_called_once_with("openrouter.ai", timeout=300)
                self.connection.request.assert_called_once()
                method, route, data, headers = self.connection.request.call_args.args
                self.assertEqual((method, route), ("POST", "/api/v1/images"))
                self.assertEqual(headers["Authorization"], "Bearer secret-router")
                expected = {"model": model, "prompt": "电车", "aspect_ratio": "2:3",
                            "resolution": "1K", "n": 1, "provider": {"allow_fallbacks": False},
                            "response_format": "b64_json"}
                if info.formats:
                    expected["output_format"] = "png"
                self.assertEqual(json.loads(data), expected)
                with Image.open(self.path) as saved:
                    self.assertEqual(saved.size, (4, 3))
                self.connection.close.assert_called_once()

    def test_model_options(self):
        settings = self.preview("--model", "FLUX 3.1", "--size", "2k", "--aspect-ratio", "4:5", "--quality", "low")
        self.assertEqual((settings["resolution"], settings["aspect_ratio"], settings["quality"]), ("2K", "4:5", "low"))
        settings = self.preview("--model", "Nano Banana 3", "--background", "transparent")
        self.assertEqual(settings["background"], "transparent")
        self.assertNotIn("quality", settings)
        self.assertNotIn("output_format", settings)
        self.env["OPENROUTER_API_KEY"] = "secret-router"
        self.reply.read.return_value = response("JPEG")
        self.invoke("-p", "x", "--model", "Qwen Image 3 Pro", "-f", str(self.path))
        with Image.open(self.path) as saved:
            self.assertEqual(saved.format, "PNG")

    def test_reject_incompatible_flags_before_connecting(self):
        self.env["OPENROUTER_API_KEY"] = "secret-router"
        for flags in (("-i", "x.png"), ("-m", "x.png"), ("--size", "400x300"),
                      ("--size", "4k"), ("--size", "portrait", "--aspect-ratio", "3:4"),
                      ("--quality", "low"), ("--moderation", "auto"), ("--format", "gif"),
                      ("--format", "jpeg", "--background", "transparent"), ("--frames", "2"),
                      ("--frame-duration", "40"), ("--compression", "0"), ("-n", "2"),
                      ("--input-fidelity", "high"), ("--user", "x"), ("-f", "output.jpg"),
                      ("--complexity", "high"), ("--format", "svg"), ("--svg-model", "auto"),
                      ("--svg-effort", "medium")):
            with self.subTest(flags=flags):
                self.invoke("-p", "x", "--model", "Seedream 5.5", *flags, expected=2)
        for name in ("google/typo", "gpt-image-2.6-flar", "seedream", ""):
            self.invoke("-p", "x", "--model", name, expected=2)
        self.invoke("-p", "x", "--aspect-ratio", "1:1", expected=2)
        self.connect.assert_not_called()

    def test_no_cross_account_fallback(self):
        self.env["OPENAI_API_KEY"] = "secret-direct"
        self.assertIn("OPENROUTER_API_KEY", self.invoke("-p", "x", "--model", "Nano Banana 3", expected=2))
        self.env.clear()
        self.env["OPENROUTER_API_KEY"] = "secret-router"
        self.assertIn("OPENAI_API_KEY", self.invoke("-p", "x", expected=2))
        self.connect.assert_not_called()

    def test_no_retries_no_overwrite_and_no_echo_of_invalid_response(self):
        self.env.update(OPENAI_API_KEY="secret-direct", OPENROUTER_API_KEY="secret-router")
        self.path.write_bytes(b"original")
        for status, data in ((403, b"secret"), (429, b"secret"), (302, b"secret"),
                             (200, b'{"data":[]}'), (200, b'{"data":[{"url":"secret"}]}'),
                             (200, b'{"data":[{"b64_json":"!!!!"}]}'), (200, b'{"data":[{"b64_json":"YWJj"}]}'),
                             (200, b"secret"), (200, TimeoutError("secret"))):
            with self.subTest(status=status, data=data):
                self.connect.reset_mock()
                self.reply.status = status
                self.reply.read.side_effect = [data]
                err = self.invoke("-p", "x", "--model", "FLUX 3.1", "-f", str(self.path), expected=1)
                self.assertIn("OpenRouter", err)
                self.assertEqual(self.path.read_bytes(), b"original")
                self.connection.request.assert_called_once()
                self.connection.close.assert_called_once()
