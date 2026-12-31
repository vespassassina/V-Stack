import unittest

from helpers import scripts  # noqa: F401
import color
import palette

BASE = {
    "neutral": {"hue": 250, "chroma": 0.01},
    "accent": {"hue": 255, "chroma": 0.15},
    "success": 150, "warning": 75, "danger": 25,
}


class Ramp(unittest.TestCase):
    def test_twelve_steps_light_to_dark_in_light_mode(self):
        r = palette.ramp(250, 0.1, "light")
        self.assertEqual(len(r), 12)
        Ls = [color.hex_to_oklch(h)[0] for h in r]
        self.assertEqual(Ls, sorted(Ls, reverse=True))

    def test_dark_mode_goes_dark_to_light(self):
        Ls = [color.hex_to_oklch(h)[0] for h in palette.ramp(250, 0.1, "dark")]
        self.assertEqual(Ls, sorted(Ls))


class Roles(unittest.TestCase):
    def test_has_core_roles(self):
        roles = palette.roles(BASE, "light")
        for name in ("bg", "surface", "border", "text", "text-muted", "accent",
                     "accent-fg", "danger", "focus"):
            self.assertIn(name, roles)

    def test_every_pair_passes_for_many_hues_and_both_modes(self):
        for hue in range(0, 360, 30):
            for chroma in (0.05, 0.15, 0.25):
                c = dict(BASE, accent={"hue": hue, "chroma": chroma},
                         neutral={"hue": hue, "chroma": 0.02})
                for mode in ("light", "dark"):
                    failures = palette.check(palette.roles(c, mode))
                    self.assertEqual(failures, [], f"hue {hue} chroma {chroma} {mode}")

    def test_dark_lift_raises_dark_backgrounds_and_borders(self):
        flat = palette.roles(BASE, "dark")
        lifted = palette.roles(dict(BASE, darkLift=0.04), "dark")
        L = lambda h: color.hex_to_oklch(h)[0]  # noqa: E731
        # border-strong is left out: contrast pushes it, so its lift is smaller.
        for role in ("bg", "surface", "surface-hover", "border", "accent-subtle"):
            self.assertAlmostEqual(L(lifted[role]) - L(flat[role]), 0.04, delta=0.006, msg=role)
        self.assertEqual(lifted["text"], flat["text"])

    def test_dark_lift_leaves_light_mode_alone(self):
        self.assertEqual(palette.roles(dict(BASE, darkLift=0.08), "light"),
                         palette.roles(BASE, "light"))

    def test_every_pair_passes_at_full_dark_lift(self):
        for hue in range(0, 360, 30):
            c = dict(BASE, darkLift=0.08, accent={"hue": hue, "chroma": 0.25},
                     neutral={"hue": hue, "chroma": 0.02})
            self.assertEqual(palette.check(palette.roles(c, "dark")), [], f"hue {hue}")

    def test_check_reports_a_bad_pair(self):
        roles = palette.roles(BASE, "light")
        roles["text-muted"] = roles["bg"]
        failures = palette.check(roles)
        self.assertTrue(any(f[0] == "text-muted" for f in failures))


if __name__ == "__main__":
    unittest.main()
