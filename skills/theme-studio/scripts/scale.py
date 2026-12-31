"""Type, spacing, radius, shadow and density scales."""

TYPE_STEPS = {"xs": -2, "sm": -1, "base": 0, "lg": 1, "xl": 2, "2xl": 3, "3xl": 4, "4xl": 5}
SPACE_STEPS = [0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24]

DENSITY = {  # control height, horizontal padding, gap, in px
    "compact": {"control": 32, "padX": 10, "gap": 8},
    "regular": {"control": 36, "padX": 12, "gap": 12},
    "comfy": {"control": 44, "padX": 16, "gap": 16},
}

SHADOWS = {
    "none": {"sm": "none", "md": "none", "lg": "none"},
    "soft": {
        "sm": "0 1px 2px rgb(0 0 0 / 0.05)",
        "md": "0 2px 8px -2px rgb(0 0 0 / 0.08), 0 1px 2px rgb(0 0 0 / 0.04)",
        "lg": "0 12px 32px -8px rgb(0 0 0 / 0.14), 0 2px 6px rgb(0 0 0 / 0.05)",
    },
    "crisp": {
        "sm": "0 1px 0 rgb(0 0 0 / 0.06)",
        "md": "0 1px 0 rgb(0 0 0 / 0.06), 0 2px 4px -1px rgb(0 0 0 / 0.10)",
        "lg": "0 1px 0 rgb(0 0 0 / 0.06), 0 8px 16px -4px rgb(0 0 0 / 0.16)",
    },
}


def type_scale(base, ratio, leading=1.5):
    out = {}
    for name, n in TYPE_STEPS.items():
        size = round(base * ratio ** n)
        # big text needs less line height to look set, not spaced
        lead = round(max(1.1, leading - 0.07 * max(n, 0)), 2)
        out[name] = {"size": size, "leading": lead}
    return out


def space_scale(base):
    return {str(s): s * base for s in SPACE_STEPS}


def radius_scale(r):
    return {"sm": round(r * 0.5), "md": r, "lg": round(r * 1.5), "xl": r * 2, "full": 9999}
