import json
import shutil
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT, scripts  # noqa: F401
import build
import preview
import theme


class DefaultMode(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / "design").mkdir()

    def tearDown(self):
        shutil.rmtree(self.dir)

    def project(self, **knobs):
        t = json.loads((ROOT / "presets" / "quiet.json").read_text())
        t.update(knobs)
        (self.dir / "design" / "theme.json").write_text(json.dumps(t))
        build.build(self.dir)
        return lambda name: (self.dir / name).read_text()

    def test_mode_defaults_to_system(self):
        self.assertEqual(theme.normalise({"name": "x"})["mode"], "system")

    def test_unknown_mode_is_an_error_with_the_default(self):
        with self.assertRaises(theme.ThemeError) as e:
            theme.normalise({"name": "x", "mode": "night"})
        self.assertIn("system", str(e.exception))

    def test_dark_first_css_is_dark_unless_asked_for_light(self):
        read = self.project(mode="dark")
        css = read("design/tokens.css")
        self.assertNotIn("prefers-color-scheme", css)
        self.assertIn(':root[data-theme="light"]', css)
        dark_text = build.tokens(theme.load(self.dir / "design" / "theme.json"))["color"]["dark"]["text"]
        root = css.split(":root {", 1)[1].split("}", 1)[0]
        self.assertIn("color-scheme: dark", root)
        self.assertIn(dark_text, root)

    def test_system_css_follows_the_os(self):
        self.assertIn("prefers-color-scheme: dark", self.project()("design/tokens.css"))

    def test_swift_exposes_the_scheme(self):
        self.assertIn("static let colorScheme: ColorScheme? = .dark", self.project(mode="dark")("design/Theme.swift"))
        self.assertIn("static let colorScheme: ColorScheme? = nil", self.project()("design/Theme.swift"))

    def test_design_md_tells_agents_the_default(self):
        md = self.project(mode="dark")("DESIGN.md")
        self.assertIn("Dark first", md)
        self.assertIn(".preferredColorScheme(Theme.colorScheme)", md)

    def test_preview_opens_in_the_project_mode_and_is_named(self):
        self.project(mode="dark", name="Booth")
        page = preview.write(self.dir, []).read_text()
        self.assertIn('data-default-mode="dark"', page)
        self.assertIn("<title>Booth theme</title>", page)


if __name__ == "__main__":
    unittest.main()
