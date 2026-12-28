"""Build the real OCT scan used on the home and software pages (needs pillow and numpy).

    python scripts/draw_scan.py path/to/Spectralis-vol-analyzer

Reads two example figures from https://github.com/farhadabedinzadeh/Spectralis-vol-analyzer
(MIT). Both show B-scan 256 of a public healthy-eye sample volume (healthy_OS.vol) from
https://github.com/MedVisBonn/eyepydata (MIT). No private data is involved. Writes
images/optimized/oct-scan.webp and _includes/oct-layers.svg, where each boundary is traced
from the coloured line in the segmentation figure.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FIGURES = Path(sys.argv[1]) / "examples/healthy_OS/figures"
WIDTH, HEIGHT = 1440, 400          # drawing size
TOP, BOTTOM = 0.15, 0.62           # part of the scan depth that is shown
GROUND, LIGHT = (21, 22, 24), (232, 236, 238)  # --scan, and the brightest tissue

# Axes area of each figure, in pixels: left, top, right, bottom.
scan = Image.open(FIGURES / "02_representative_bscans.png").convert("L").crop((1151, 63, 1863, 758))
plot = np.asarray(Image.open(FIGURES / "04_segmentation_overlay.png").convert("RGB")).astype(int)[62:986, 20:974]

h = scan.height
view = scan.crop((0, round(TOP * h), scan.width, round(BOTTOM * h))).resize((WIDTH, HEIGHT), Image.LANCZOS)
level = np.clip((np.asarray(view).astype(float) - 26) / 200, 0, 1)[..., None] ** 0.9
fade = np.clip(np.linspace(1, 0, HEIGHT) / 0.3, 0, 1)[:, None, None]
pixels = np.array(GROUND) + (np.array(LIGHT) - np.array(GROUND)) * level * fade * 0.8
Image.fromarray(pixels.round().astype("uint8")).save(ROOT / "images/optimized/oct-scan.webp", quality=62, method=6)

ROWS = plot.shape[0]
COLOURS = {"blue": (31, 119, 180), "orange": (255, 127, 14), "green": (44, 160, 44), "red": (214, 39, 40),
           "purple": (148, 103, 189), "brown": (140, 86, 75), "pink": (227, 119, 194), "olive": (188, 189, 34)}


def trace(colour, low=0.0, high=1.0):
    """Median row of one plotted line in every column, as a fraction of scan depth."""
    hit = np.abs(plot - np.array(COLOURS[colour])).sum(2) < 60
    hit[: int(low * ROWS)] = hit[int(high * ROWS):] = False
    cols = [c for c in range(hit.shape[1]) if hit[:, c].any()]
    rows = [np.median(np.flatnonzero(hit[:, c])) / ROWS for c in cols]
    full = np.interp(np.arange(hit.shape[1]), cols, rows)
    pad = np.pad(full, 7, mode="edge")
    return np.convolve(pad, np.ones(15) / 15, mode="valid"), len(cols) / hit.shape[1]


LINES = [("ILM", "blue", 0, .30), ("RNFL", "orange", 0, 1), ("GCL", "green", 0, 1), ("IPL", "red", 0, 1), ("INL", "purple", 0, .345),
         ("OPL", "brown", 0, .345), ("ELM", "brown", .345, 1), ("PR1", "pink", 0, 1), ("RPE", "olive", 0, 1), ("BM", "blue", .36, 1)]
curves = {}
for name, *spec in LINES:
    curves[name], seen = trace(*spec)
    print(f"{name:5} traced in {seen:.0%} of columns, depth {curves[name].min():.3f} to {curves[name].max():.3f}")
# At the pit the ILM is hidden under other lines, so take the topmost line of any colour there.
shown = np.ptp(plot, axis=2) > 60
shown[: int(0.2 * ROWS)] = shown[int(0.345 * ROWS):] = False
found = np.flatnonzero(shown.any(0))
top = np.interp(np.arange(shown.shape[1]), found, shown.argmax(0)[found] / ROWS)
top = np.convolve(np.pad(top, 7, mode="edge"), np.ones(15) / 15, mode="valid")
curves["ILM"] = np.where(top > curves["ILM"], top, curves["ILM"])
order = [name for name, *_ in LINES]
for above, below in zip(order, order[1:]):      # lines drawn later hide earlier ones at the fovea
    curves[below] = np.maximum(curves[below], curves[above])

BANDS = [("rnfl", "Retinal nerve fibre layer", "ILM", "RNFL"), ("gcipl", "Ganglion cell and inner plexiform layers", "RNFL", "IPL"),
         ("inl", "Inner nuclear layer", "IPL", "INL"), ("opl", "Outer plexiform layer", "INL", "OPL"),
         ("onl", "Outer nuclear layer", "OPL", "ELM"), ("is", "Photoreceptor inner segments", "ELM", "PR1"),
         ("os", "Photoreceptor outer segments", "PR1", "RPE"), ("rpe", "Retinal pigment epithelium", "RPE", "BM")]


def points(name):
    c = curves[name]
    return [(WIDTH * i / (len(c) - 1), (c[i] - TOP) / (BOTTOM - TOP) * HEIGHT) for i in np.linspace(0, len(c) - 1, 121).astype(int)]


path = lambda pts: "M" + "L".join(f"{x:.0f} {y:.1f}" for x, y in pts)
bands = "\n".join(f'<path class="band" data-layer="{k}" data-name="{n}" d="{path(points(a))}L{path(points(b)[::-1])[1:]}Z"/>' for k, n, a, b in BANDS)
edges = "\n".join(f'<path class="edge" d="{path(points(n))}"/>' for n in order if n != "GCL")
(ROOT / "_includes/oct-layers.svg").write_text(
    f'<svg class="layers-svg" viewBox="0 0 {WIDTH} {HEIGHT}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">\n'
    f'<image href="{{{{ \'/images/optimized/oct-scan.webp\' | relative_url }}}}" width="{WIDTH}" height="{HEIGHT}" preserveAspectRatio="none"/>\n{bands}\n{edges}\n</svg>\n',
    encoding="utf-8", newline="\n")
