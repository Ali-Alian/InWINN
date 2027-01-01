"""Makes the wood veneers for doors and frames: one tree, cut and colored in twelve ways.

    python build.py

Real veneer is a thin slice of a log. So this grows a log with yearly rings, slices it from top to
bottom, and adds what you see up close: fibers, pores and a few darker years. The result goes to
backend/design/colors/. Afterwards run tools/web-assets.
"""
from pathlib import Path

import numpy as np
from PIL import Image

COLORS = Path(__file__).resolve().parents[2] / "backend/design/colors"
W, H = 1200, 2664  # pixels for 95.6 x 212.3 cm, the door with its frame
CM = W / 95.6

# For every wood: light part of a year, dark part, pores, then
#   year: width of a yearly ring in cm, contrast: of the rings, pore: how many and how dark, streak: of the color along the board
WOODS = {
    "white-oak": ("#D9C7AC", "#BFA884", "#9C835F", dict(year=0.95, contrast=0.60, pore=0.55, streak=0.35)),
    "natural-oak": ("#C9A878", "#A9814F", "#7C5A34", dict(year=0.95, contrast=0.68, pore=0.60, streak=0.40)),
    "honey-oak": ("#B28A58", "#85592F", "#66401D", dict(year=0.90, contrast=0.68, pore=0.60, streak=0.45)),
    "gray-oak": ("#A89B89", "#7C6F5F", "#5E5447", dict(year=0.95, contrast=0.65, pore=0.60, streak=0.40)),
    "smoked-oak": ("#806650", "#5E4734", "#3B2B1F", dict(year=0.95, contrast=0.65, pore=0.60, streak=0.45)),
    "ash": ("#DCCBB0", "#BDA27C", "#9F8562", dict(year=1.25, contrast=0.85, pore=0.35, streak=0.30)),
    "beech": ("#C8A37F", "#AC8460", "#96694A", dict(year=0.80, contrast=0.35, pore=0.30, streak=0.35)),
    "cherry": ("#9A6A49", "#754930", "#66351D", dict(year=0.90, contrast=0.45, pore=0.22, streak=0.60)),
    "teak": ("#A17748", "#70492A", "#4F3018", dict(year=0.85, contrast=0.62, pore=0.40, streak=0.75)),
    "mahogany": ("#7A4630", "#562C1E", "#3B1A10", dict(year=0.75, contrast=0.40, pore=0.60, streak=0.65)),
    "walnut": ("#73513A", "#47301F", "#281910", dict(year=0.90, contrast=0.62, pore=0.50, streak=0.90)),
    "wenge": ("#4A3528", "#2E2019", "#170F0B", dict(year=0.42, contrast=0.85, pore=0.45, streak=0.40)),
}


def linear(color):
    value = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return value ** 2.2


def noise(random, across, along):
    """Soft random values between about -2 and 2. Across and along say how large the spots are, in cm."""
    fy, fx = np.fft.fftfreq(H)[:, None] * CM, np.fft.rfftfreq(W)[None] * CM
    spectrum = np.fft.rfft2(random.normal(size=(H, W))) * np.exp(-((fx * across) ** 2 + (fy * along) ** 2) * 4)
    made = np.fft.irfft2(spectrum, (H, W))
    return made / made.std()


def veneer(seed, light, dark, pores, year, contrast, pore, streak):
    random = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W] / CM
    # The slice runs beside the middle of the log. Where it comes close to it, the rings form pointed arches.
    middle = random.uniform(36, 60) + 3.0 * noise(random, 400, 90)[:, :1]
    depth = 6.5 + 2.4 * np.sin(y / random.uniform(42, 60) + random.uniform(0, 6)) + 0.055 * y + 0.7 * noise(random, 60, 45)
    radius = np.hypot((x - middle) * 0.8 + 0.55 * noise(random, 14, 60) + 0.07 * noise(random, 1.6, 22), depth)
    years = radius / (0.72 * year) + 0.35 * noise(random, 9, 70) + 0.10 * noise(random, 0.14, 5) + 0.05 * noise(random, 0.08, 1.6)
    number, part = np.floor(years).astype(int), years % 1
    number -= number.min()
    # Within a year the wood slowly gets darker, then starts light again
    ring = part ** 2.2 * np.clip((1 - part) / 0.16, 0, 1)
    ring *= random.uniform(0.45, 1.0, number.max() + 2)[number]
    shade = 1.35 * contrast * ring
    tint = random.normal(0, 1, number.max() + 3)
    shade += 0.10 * streak * (tint[number] * (1 - part) + tint[number + 1] * part)
    # Darker and lighter stripes along the board, and fine fibers
    shade += streak * (0.15 * noise(random, 5, 120) + 0.12 * noise(random, 1.3, 90) + 0.10 * noise(random, 0.45, 50))
    shade += 0.085 * noise(random, 0.20, 14) + 0.10 * noise(random, 0.10, 5) + 0.05 * noise(random, 0.08, 1.2)
    # Silk: soft shine across the grain, as on planed wood
    silk = 1 + 0.010 * noise(random, 4, 6) + 0.030 * noise(random, 0.12, 3)

    # Pores are short dark lines. Most of them lie in the light wood at the start of a year.
    field = noise(random, 0.07, 1.6)
    lot = 0.35 + 0.65 * np.clip(1 - part * 2.4, 0, 1)
    holes = np.clip((field - 2.05 + 1.3 * lot) * 0.9, 0, 1) * pore

    shade = np.clip(shade + 0.16, -0.15, 1.35)[..., None]
    color = linear(light) * (1 - shade) + linear(dark) * shade
    color = color * (1 - holes[..., None]) + linear(pores) * holes[..., None]
    # No two stripes have quite the same tone: some are a little redder, some a little grayer
    warm = 0.014 * noise(random, 2.5, 90) + 0.014 * noise(random, 0.5, 30)
    color *= silk[..., None] * (1 + warm[..., None] * np.array([1.0, 0.1, -1.0]))
    return Image.fromarray((np.clip(color, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype("uint8"))


if __name__ == "__main__":
    for seed, (name, (light, dark, pores, kind)) in enumerate(WOODS.items(), 11):
        veneer(seed, light, dark, pores, **kind).save(COLORS / f"{name}.jpg", quality=90)
        print(name)
