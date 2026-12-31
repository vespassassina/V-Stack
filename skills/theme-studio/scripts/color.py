"""OKLCH colour maths and WCAG contrast. Standard library only.

OKLCH is used because equal steps in L look like equal steps to the eye,
which is what makes generated ramps look even.
"""
import math

EPS = 1e-6


def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def _oklch_to_linear_rgb(L, C, H):
    a = C * math.cos(math.radians(H))
    b = C * math.sin(math.radians(H))
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )


def _in_gamut(rgb):
    return all(-EPS <= c <= 1 + EPS for c in rgb)


def oklch_to_rgb(L, C, H):
    """sRGB 0..1 floats. Out-of-gamut colours lose chroma, keep L and H."""
    L = min(max(L, 0.0), 1.0)
    rgb = _oklch_to_linear_rgb(L, C, H)
    if not _in_gamut(rgb):
        lo, hi = 0.0, C
        for _ in range(30):
            mid = (lo + hi) / 2
            if _in_gamut(_oklch_to_linear_rgb(L, mid, H)):
                lo = mid
            else:
                hi = mid
        rgb = _oklch_to_linear_rgb(L, lo, H)
    return tuple(min(max(_linear_to_srgb(min(max(c, 0.0), 1.0)), 0.0), 1.0) for c in rgb)


def oklch_to_hex(L, C, H):
    return "#" + "".join(f"{round(c * 255):02x}" for c in oklch_to_rgb(L, C, H))


def hex_to_rgb(hexstr):
    h = hexstr.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def hex_to_oklch(hexstr):
    r, g, b = (_srgb_to_linear(c) for c in hex_to_rgb(hexstr))
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    bb = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    C = math.hypot(a, bb)
    H = math.degrees(math.atan2(bb, a)) % 360
    return L, C, H


def luminance(hexstr):
    r, g, b = (_srgb_to_linear(c) for c in hex_to_rgb(hexstr))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    """WCAG 2 contrast ratio, 1..21."""
    a, b = luminance(fg), luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)
