import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT, scripts  # noqa: F401
import build
import lint
import ts


class Lint(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / "design").mkdir()
        shutil.copy(ROOT / "presets" / "quiet.json", self.dir / "design" / "theme.json")
        build.build(self.dir)

    def tearDown(self):
        shutil.rmtree(self.dir)

    def write(self, name, text):
        p = self.dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def rules(self):
        return {(f.path.name, f.line, f.rule) for f in lint.lint(self.dir)}

    def test_generated_files_are_ignored(self):
        self.assertEqual(lint.lint(self.dir), [])

    def test_raw_hex_in_css(self):
        self.write("app.css", ".a {\n  color: #ff0000;\n}\n")
        self.assertIn(("app.css", 2, "raw-colour"), self.rules())

    def test_rgb_and_named_colours(self):
        self.write("app.css", ".a { background: rgb(1 2 3); }\n.b { color: red; }\n")
        r = self.rules()
        self.assertIn(("app.css", 1, "raw-colour"), r)
        self.assertIn(("app.css", 2, "raw-colour"), r)

    def test_off_scale_px(self):
        self.write("app.css", ".a { padding: 13px; margin: 16px; max-width: 720px; }\n")
        found = [f for f in lint.lint(self.dir) if f.rule == "off-scale"]
        self.assertEqual(len(found), 1)
        self.assertIn("13px", found[0].message)

    def test_stray_font(self):
        self.write("app.css", ".a { font-family: Comic Sans MS; }\n.b { font-family: var(--font-sans); }\n")
        self.assertEqual({(n, l, r) for n, l, r in self.rules() if r == "font"}, {("app.css", 1, "font")})

    def test_tailwind_palette_and_arbitrary_values(self):
        self.write("src/App.tsx", '<div className="bg-blue-500 p-[13px] text-text">\n<p className="text-[#333]"/>\n')
        r = self.rules()
        self.assertIn(("App.tsx", 1, "tailwind-palette"), r)
        self.assertIn(("App.tsx", 1, "off-scale"), r)
        self.assertIn(("App.tsx", 2, "raw-colour"), r)

    def test_swift(self):
        self.write("App/View.swift", "\n".join([
            "Text(\"a\").foregroundColor(Color(red: 1, green: 0, blue: 0))",
            "Text(\"b\").padding(13)",
            "Text(\"c\").padding(Theme.Space.s4)",
            "Text(\"d\").foregroundStyle(.blue)",
            "Text(\"e\").font(.system(size: 17))",
        ]))
        r = self.rules()
        self.assertIn(("View.swift", 1, "raw-colour"), r)
        self.assertIn(("View.swift", 2, "off-scale"), r)
        self.assertNotIn(("View.swift", 3, "off-scale"), r)
        self.assertIn(("View.swift", 4, "raw-colour"), r)
        self.assertIn(("View.swift", 5, "font"), r)

    def test_ignore_comment_and_vendor_dirs(self):
        self.write("app.css", ".a { color: #fff; } /* ts-lint-ignore */\n")
        self.write("node_modules/x/y.css", ".a { color: #fff; }\n")
        self.assertEqual(lint.lint(self.dir), [])

    def test_finding_reads_as_path_line(self):
        self.write("app.css", ".a { color: #ff0000; }\n")
        text = str(lint.lint(self.dir)[0])
        self.assertRegex(text, r"app\.css:1: raw-colour: .+")

    def test_cli_exit_codes(self):
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as e:
                ts.main(["lint", str(self.dir)])
            self.assertEqual(e.exception.code, 0)
            self.write("app.css", ".a { color: #ff0000; }\n")
            with self.assertRaises(SystemExit) as e:
                ts.main(["lint", str(self.dir)])
            self.assertEqual(e.exception.code, 1)


class Hex(unittest.TestCase):
    def test_brand_colour_to_knobs(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ts.main(["hex", "#2563eb"])
        self.assertIn('"hue": 263', buf.getvalue())


class Library(unittest.TestCase):
    def setUp(self):
        self.lib = Path(tempfile.mkdtemp())
        self.old, ts.LIBRARY = ts.LIBRARY, self.lib
        self.proj = Path(tempfile.mkdtemp())

    def tearDown(self):
        ts.LIBRARY = self.old
        shutil.rmtree(self.lib)
        shutil.rmtree(self.proj)

    def run_cli(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ts.main(list(args))
        return buf.getvalue()

    def test_save_list_and_restore(self):
        self.run_cli("new", str(self.proj), "--from", "warm")
        self.run_cli("save", str(self.proj), "--as", "My Health App")
        self.assertIn("my-health-app", self.run_cli("presets"))
        other = Path(tempfile.mkdtemp())
        try:
            self.run_cli("new", str(other), "--from", "my-health-app")
            self.assertIn('"My Health App"', (other / "design" / "theme.json").read_text())
            self.assertTrue((other / "DESIGN.md").exists())
        finally:
            shutil.rmtree(other)

    def test_save_refuses_to_overwrite(self):
        self.run_cli("new", str(self.proj), "--from", "warm")
        self.run_cli("save", str(self.proj))
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            self.run_cli("save", str(self.proj))
        self.assertIn("--force", err.getvalue())


if __name__ == "__main__":
    unittest.main()
