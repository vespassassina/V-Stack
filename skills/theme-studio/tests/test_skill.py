import re
import unittest

from helpers import ROOT


class SkillFile(unittest.TestCase):
    def setUp(self):
        self.text = (ROOT / "SKILL.md").read_text()

    def test_frontmatter_names_the_skill_and_triggers(self):
        m = re.match(r"---\nname: theme-studio\ndescription: (.+?)\n---\n", self.text, re.S)
        self.assertIsNotNone(m)
        for word in ("BEFORE", "DESIGN.md", "SwiftUI", "redesign"):
            self.assertIn(word, m.group(1))

    def test_both_modes_are_described(self):
        self.assertIn("## Apply", self.text)
        self.assertIn("## Define", self.text)

    def test_every_referenced_file_exists(self):
        for ref in re.findall(r"`(references/[\w.-]+)`", self.text):
            self.assertTrue((ROOT / ref).exists(), ref)

    def test_every_preset_in_the_table_exists(self):
        table = self.text.split("| Preset |", 1)[1].split("\n\n", 1)[0]
        names = re.findall(r"^\| (\w+) \|", table, re.M)
        self.assertEqual(len(names), 5)
        for name in names:
            self.assertTrue((ROOT / "presets" / f"{name}.json").exists(), name)

if __name__ == "__main__":
    unittest.main()
