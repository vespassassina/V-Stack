import re
import shutil
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT, scripts  # noqa: F401
import preview
import ts


class Preview(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / "design").mkdir()
        shutil.copy(ROOT / "presets" / "quiet.json", self.dir / "design" / "theme.json")

    def tearDown(self):
        shutil.rmtree(self.dir)

    def test_one_file_with_every_section(self):
        out = preview.write(self.dir, [])
        html = out.read_text()
        self.assertEqual(out, self.dir / "design" / "preview.html")
        for section in ("type", "colour", "buttons", "form", "table", "cards", "dashboard", "phone"):
            self.assertIn(f'data-section="{section}"', html)
        self.assertIn('data-action="mode"', html)

    def test_compare_adds_a_frame_and_a_switch_per_theme(self):
        html = preview.write(self.dir, [ts.find_theme("bold"), ts.find_theme("editorial")]).read_text()
        self.assertEqual(len(re.findall(r'class="ts-frame"', html)), 3)
        self.assertIn('data-ts="bold"', html)
        self.assertIn("Newsreader", html)
        self.assertIn('data-action="compare"', html)

    def test_presets_only_without_a_project_theme(self):
        empty = Path(tempfile.mkdtemp())
        try:
            out = preview.write(empty, [ts.find_theme("warm")], empty / "p.html")
            self.assertIn('data-ts="warm"', out.read_text())
        finally:
            shutil.rmtree(empty)

    def test_nothing_to_show_is_an_error(self):
        empty = Path(tempfile.mkdtemp())
        try:
            with self.assertRaises(Exception) as e:
                preview.write(empty, [])
            self.assertIn("ts.py new", str(e.exception))
        finally:
            shutil.rmtree(empty)

    def test_no_raw_colours_in_specimen_markup(self):
        html = preview.write(self.dir, []).read_text()
        body = html.split("<body", 1)[1]
        body = re.sub(r'<code class="hex">#[0-9a-f]{6}</code>', "", body)
        body = re.sub(r"<style.*?</style>", "", body, flags=re.S)
        self.assertNotRegex(body, r"#[0-9a-fA-F]{6}\b")


if __name__ == "__main__":
    unittest.main()
