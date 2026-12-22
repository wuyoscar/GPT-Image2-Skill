import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace as Item
from unittest.mock import patch

from gpt_image_cli import cli


class OutputTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.path = self.root / 'render.v1.png'
        self.first = self.root / 'render.v1_0.png'
        self.good = Item(b64_json='bmV3')

    def test_invalid_second_item_preserves_existing_batch(self):
        self.first.write_bytes(b'previous')
        for bad in (Item(), Item(b64_json='!!!!'), Item(b64_json='YQ'), Item(b64_json='   ')):
            with self.subTest(item=bad), self.assertRaisesRegex(ValueError, 'item 1'):
                cli.write_outputs([self.good, bad], self.path, 2)
            self.assertEqual(self.first.read_bytes(), b'previous')
            self.assertEqual(list(self.root.iterdir()), [self.first])

    @patch('urllib.request.urlopen')
    def test_empty_download_discards_staging_files(self, download):
        download.return_value = io.BytesIO(b'')
        with self.assertRaisesRegex(ValueError, 'item 1 is empty'):
            cli.write_outputs([self.good, Item(url='https://example.org')], self.path, 2)
        self.assertFalse(list(self.root.iterdir()))

    @patch('urllib.request.urlopen')
    def test_mixed_sources_keep_order_and_names(self, download):
        download.return_value = io.BytesIO(b'second')
        self.first.write_bytes(b'old')
        items = [Item(b64_json='bm\nV3', url='unused'), Item(url='https://example.org')]
        paths = cli.write_outputs(items, self.path, 2)
        download.assert_called_once_with('https://example.org', timeout=300)
        self.assertEqual(paths, [self.first, self.root / 'render.v1_1.png'])
        self.assertEqual([p.read_bytes() for p in paths], [b'new', b'second'])
        self.assertCountEqual(self.root.iterdir(), paths)

    def test_single_path_cannot_be_reused_by_extra_item(self):
        with self.assertRaisesRegex(ValueError, 'multiple images'):
            cli.write_outputs([self.good, self.good], self.path, 1)
        self.assertFalse(self.path.exists())

    def test_staging_write_failure_preserves_destination(self):
        self.path.write_bytes(b'original')
        with patch.object(Path, 'write_bytes', side_effect=OSError('disk full')):
            with self.assertRaisesRegex(OSError, 'disk full'):
                cli.write_outputs([self.good], self.path, 1)
        self.assertEqual(self.path.read_bytes(), b'original')
        self.assertEqual(list(self.root.iterdir()), [self.path])

    def test_cli_download_failure_does_not_expose_signed_url(self):
        url = 'https://example.org/image?signature=private'
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.dict(os.environ, OPENAI_API_KEY='offline'),
            patch.object(cli, '_load_env_chain'),
            patch.object(cli, 'OpenAI'),
            patch.object(cli, 'call_generate', return_value=Item(data=[Item(url=url)])),
            patch('urllib.request.urlopen', side_effect=TimeoutError(url)),
            patch('sys.argv', ['gpt-image', '-p', 'test', '-f', str(self.path)]),
            redirect_stdout(stdout), redirect_stderr(stderr),
        ):
            self.assertEqual(cli.main(), 1)
        self.assertEqual(stdout.getvalue(), '')
        self.assertIn('response item 0', stderr.getvalue())
        self.assertNotIn('private', stderr.getvalue())
        self.assertFalse(self.path.exists())
