import unittest

from helpers import scripts  # noqa: F401  (puts scripts/ on sys.path)
import color


class OklchToHex(unittest.TestCase):
    def assertHexClose(self, got, want, tol=1):
        g = [int(got[i:i + 2], 16) for i in (1, 3, 5)]
        w = [int(want[i:i + 2], 16) for i in (1, 3, 5)]
        for a, b in zip(g, w):
            self.assertLessEqual(abs(a - b), tol, f"{got} vs {want}")

    def test_reference_primaries(self):
        self.assertHexClose(color.oklch_to_hex(0.6279554, 0.2576833, 29.2338851), "#ff0000")
        self.assertHexClose(color.oklch_to_hex(0.8664396, 0.2948272, 142.4953389), "#00ff00")
        self.assertHexClose(color.oklch_to_hex(0.4520137, 0.3132140, 264.0520206), "#0000ff")

    def test_white_and_black(self):
        self.assertEqual(color.oklch_to_hex(1, 0, 0), "#ffffff")
        self.assertEqual(color.oklch_to_hex(0, 0, 0), "#000000")

    def test_round_trip(self):
        for h in ("#3b82f6", "#16a34a", "#f5f5f4", "#7c2d12"):
            self.assertHexClose(color.oklch_to_hex(*color.hex_to_oklch(h)), h)

    def test_out_of_gamut_is_clamped_by_chroma(self):
        hexed = color.oklch_to_hex(0.7, 0.5, 250)
        self.assertRegex(hexed, r"^#[0-9a-f]{6}$")
        # hue survives the clamp
        _, _, h = color.hex_to_oklch(hexed)
        self.assertLess(abs(h - 250), 8)


class Contrast(unittest.TestCase):
    def test_black_on_white_is_21(self):
        self.assertAlmostEqual(color.contrast("#000000", "#ffffff"), 21, places=2)

    def test_symmetric(self):
        self.assertAlmostEqual(color.contrast("#777777", "#ffffff"),
                               color.contrast("#ffffff", "#777777"))

    def test_known_grey(self):
        self.assertAlmostEqual(color.contrast("#777777", "#ffffff"), 4.48, places=2)


if __name__ == "__main__":
    unittest.main()
