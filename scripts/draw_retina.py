"""Draw the retinal-layer schematics used across the site (standard library only).

Writes _includes/fovea-rule.svg (the page divider) and visit-{1,2,3}.svg with eye-{1,2,3}.svg (one eye over three visits). Curves follow the normal order and typical relative
thickness of the macular layers. They are illustrative and contain no patient data.
"""
from math import cos, exp, radians, sin
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "_includes"

LAYERS = [
    ("rnfl", "Retinal nerve fibre layer"),
    ("gcipl", "Ganglion cell and inner plexiform layers"),
    ("inl", "Inner nuclear layer"),
    ("opl", "Outer plexiform layer"),
    ("onl", "Outer nuclear layer"),
    ("is", "Photoreceptor inner segments"),
    ("os", "Photoreceptor outer segments"),
    ("rpe", "Retinal pigment epithelium"),
    ("choroid", "Choroid"),
]


def thickness(x, choroid=1.0):
    """Layer thicknesses in micrometres at x mm from the fovea (nasal is positive)."""
    r = abs(x)
    open_ = lambda w: 1 - exp(-((r / w) ** 2))
    ring = 0.5 + 0.5 * exp(-(((r - 1.05) / 1.0) ** 2))
    nasal = 46 / (1 + exp(-(x - 1.9) / 0.55))
    return [
        5 + 14 * open_(0.8) + nasal * open_(0.8),
        9 + 92 * open_(0.62) * ring,
        9 + 36 * open_(0.55) * (0.6 + 0.4 * ring),
        13 + 17 * open_(0.5),
        60 + 48 * exp(-((r / 0.62) ** 2)),
        25 + 4 * exp(-((r / 0.4) ** 2)),
        30 + 16 * exp(-((r / 0.32) ** 2)),
        19,
        choroid * (215 + 70 * exp(-(((x + 0.3) / 1.9) ** 2)) - 14 * x + 9 * sin(2.3 * x + 1) + 5 * sin(5.1 * x)),
    ]


def boundaries(width, half_mm, scale, base, bend, choroid=1.0, steps=120):
    """Ten boundary curves, top to bottom, as lists of points."""
    curves = [[] for _ in range(len(LAYERS) + 1)]
    for i in range(steps + 1):
        x = -half_mm + 2 * half_mm * i / steps
        t = thickness(x, choroid)
        y = base - bend * x * x - sum(t[:8]) * scale
        px = width * i / steps
        curves[0].append((px, y))
        for n, value in enumerate(t):
            y += value * scale
            curves[n + 1].append((px, y))
    return curves


def line(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)


def band(top, bottom):
    return line(top) + "L" + line(bottom[::-1])[1:] + "Z"


def visit(choroid):
    c = boundaries(240, 2.6, 0.17, 78, 1.4, choroid, 60)
    keep = [0, 2, 3, 5, 7, 8, 9]
    lines = "".join(f'<path class="edge" d="{line(c[i])}"/>' for i in keep)
    return f'<svg viewBox="0 0 240 140" aria-hidden="true" focusable="false"><path class="mark" d="{band(c[8], c[9])}"/>{lines}</svg>\n'


def eye(length, height=94, cx=118, cy=54):
    """A globe in side view, cornea on the left, with its axial length marked beneath."""
    rx, ry = length / 2, height / 2
    x, dy = cx - rx * cos(radians(38)), ry * sin(radians(38))
    apex, back = cx - rx - 5, cx + rx
    control = 2 * apex - x
    return (
        '<svg viewBox="0 0 240 124" aria-hidden="true" focusable="false">'
        f'<path class="edge" d="M{x:.1f} {cy - dy:.1f}A{rx:.1f} {ry:.1f} 0 1 1 {x:.1f} {cy + dy:.1f}"/>'
        f'<path class="edge" d="M{x:.1f} {cy - dy:.1f}Q{control:.1f} {cy} {x:.1f} {cy + dy:.1f}"/>'
        f'<ellipse class="edge" cx="{x + 5:.1f}" cy="{cy}" rx="7" ry="17"/>'
        f'<path class="mark-line" d="M{apex:.1f} 114H{back:.1f}M{apex:.1f} 109v10M{back:.1f} 109v10"/></svg>\n'
    )


for n, factor in enumerate((1.0, 0.88, 0.76), 1):
    (OUT / f"visit-{n}.svg").write_text(visit(factor), encoding="utf-8", newline="\n")
for n, length in enumerate((96, 108, 122), 1):
    (OUT / f"eye-{n}.svg").write_text(eye(length), encoding="utf-8", newline="\n")
curve = boundaries(1440, 3.4, 0.1, 60, 0)[0]
(OUT / "fovea-rule.svg").write_text(
    f'<svg class="fovea-rule" viewBox="0 20 1440 24" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path d="{line(curve)}"/></svg>\n',
    encoding="utf-8", newline="\n")
