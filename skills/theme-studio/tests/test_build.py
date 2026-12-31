import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT, scripts  # noqa: F401
import build
import palette
import scale
import theme

PRESETS = sorted((ROOT / "presets").glob("*.json"))


class Scales(unittest.TestCase):
    def test_type_scale_is_modular(self):
        t = scale.type_scale(16, 1.25)
        self.assertEqual(t["base"]["size"], 16)
        self.assertEqual(t["lg"]["size"], 20)
        self.assertEqual(t["sm"]["size"], 13)
        sizes = [v["size"] for v in t.values()]
        self.assertEqual(sizes, sorted(sizes))

    def test_headings_get_tighter_line_height(self):
        t = scale.type_scale(16, 1.25, 1.5)
        self.assertEqual(t["base"]["leading"], 1.5)
        self.assertLess(t["4xl"]["leading"], t["base"]["leading"])

    def test_space_scale_is_multiples_of_base(self):
        s = scale.space_scale(4)
        self.assertEqual(s["4"], 16)
        self.assertTrue(all(v % 4 == 0 for v in s.values()))


class ThemeLoading(unittest.TestCase):
    def test_defaults_fill_missing_knobs(self):
        t = theme.normalise({"name": "x", "color": {"accent": {"hue": 20, "chroma": 0.1}}})
        self.assertEqual(t["type"]["base"], 16)
        self.assertIn("neutral", t["color"])

    def test_bad_value_names_the_field(self):
        with self.assertRaises(theme.ThemeError) as e:
            theme.normalise({"name": "x", "radius": "big"})
        self.assertIn("radius", str(e.exception))

    def test_dark_lift_out_of_range_names_the_field(self):
        with self.assertRaises(theme.ThemeError) as e:
            theme.normalise({"name": "x", "color": {"darkLift": 0.2}})
        self.assertIn("darkLift", str(e.exception))

    def test_dark_lift_kept_when_set(self):
        t = theme.normalise({"name": "x", "color": {"darkLift": 0.04}})
        self.assertEqual(t["color"]["darkLift"], 0.04)

    def test_unknown_shadow_is_an_error(self):
        with self.assertRaises(theme.ThemeError) as e:
            theme.normalise({"name": "x", "shadow": "glow"})
        self.assertIn("soft", str(e.exception))


class Presets(unittest.TestCase):
    def test_there_are_five(self):
        self.assertEqual(len(PRESETS), 5)

    def test_every_preset_passes_contrast_in_both_modes(self):
        for p in PRESETS:
            t = theme.load(p)
            for mode in ("light", "dark"):
                self.assertEqual(palette.check(palette.roles(t["color"], mode)), [], p.name)


class Outputs(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.dir)

    def build_preset(self, name="quiet"):
        (self.dir / "design").mkdir()
        shutil.copy(ROOT / "presets" / f"{name}.json", self.dir / "design" / "theme.json")
        return build.build(self.dir)

    def test_writes_all_outputs(self):
        written = self.build_preset()
        names = {p.name for p in written}
        self.assertEqual(names, {"tokens.json", "tokens.css", "base.css", "theme.css",
                                 "Theme.swift", "DESIGN.md"})
        self.assertTrue((self.dir / "DESIGN.md").exists())

    def test_css_declares_every_var_it_uses(self):
        self.build_preset()
        css = "".join((self.dir / "design" / f).read_text() for f in ("tokens.css", "base.css"))
        self.assertEqual(css.count("{"), css.count("}"))
        declared = set(re.findall(r"(--[\w-]+)\s*:", css))
        used = set(re.findall(r"var\((--[\w-]+)\)", css))
        self.assertEqual(used - declared, set())

    def test_css_has_both_modes(self):
        self.build_preset()
        css = (self.dir / "design" / "tokens.css").read_text()
        self.assertIn("prefers-color-scheme: dark", css)
        self.assertIn('[data-theme="dark"]', css)

    def test_tailwind_theme_maps_colours_to_vars(self):
        self.build_preset()
        tw = (self.dir / "design" / "theme.css").read_text()
        self.assertIn("@theme inline", tw)
        self.assertIn("--color-accent: var(--accent);", tw)

    def test_tokens_json_has_dtcg_values(self):
        self.build_preset()
        tokens = json.loads((self.dir / "design" / "tokens.json").read_text())
        self.assertEqual(tokens["color"]["light"]["bg"]["$type"], "color")
        self.assertRegex(tokens["color"]["dark"]["text"]["$value"], r"^#[0-9a-f]{6}$")

    def test_design_md_names_real_tokens(self):
        self.build_preset("editorial")
        md = (self.dir / "DESIGN.md").read_text()
        self.assertIn("Editorial", md)
        self.assertIn("--accent", md)
        self.assertNotIn("$", md.replace("$value", ""))

    def test_swift_system_font_is_san_francisco(self):
        line = build._swift_font("system-ui", 20, ".bold", ".title3", ".default")
        self.assertIn('".AppleSystemUIFont"', line)
        self.assertIn("relativeTo: .title3", line)

    @unittest.skipUnless(shutil.which("swiftc"), "swiftc not installed")
    def test_swift_typechecks(self):
        for p in PRESETS:
            with self.subTest(p.stem):
                d = Path(tempfile.mkdtemp())
                (d / "design").mkdir()
                shutil.copy(p, d / "design" / "theme.json")
                build.build(d)
                r = subprocess.run(["swiftc", "-typecheck", str(d / "design" / "Theme.swift")],
                                   capture_output=True, text=True)
                shutil.rmtree(d)
                self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
