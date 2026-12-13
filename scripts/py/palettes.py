"""Driver palettes shared by Figs. 1, 2 and 4 (approved by the authors, Dec 2026).
Each driver has its own sequential palette, light = least severe, dark = most severe
(R1: sequential instead of categorical scales). Edge uses the reds of the MapBiomas
platform legend, fire keeps the palette of the submitted version."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, to_hex

def _seq(cols, n):
    cm = LinearSegmentedColormap.from_list("x", cols)
    return [to_hex(cm(x)) for x in np.linspace(0, 1, n)]

def _brewer(name, n, lo=0.3):
    return [to_hex(c) for c in plt.get_cmap(name)(np.linspace(lo, 1, n))]

EDGE_ANCHORS = ["#f6dcdc", "#d68c8d", "#bc4749", "#6e1f22"]
FIRE = ["#fade70", "#a36735", "#8c4b35", "#6b3334"]

def palette(driver, n):
    """n colours ordered from least to most severe."""
    if driver == "edge":
        return _seq(EDGE_ANCHORS, n)
    if driver == "patch":
        return _brewer("Greys", n)
    if driver == "isolation":
        return _brewer("Purples", n)
    if driver == "fire":
        return FIRE if n == 4 else _seq(FIRE, n)
    raise ValueError(driver)

def cmap(driver):
    """continuous 0-100 % map for Fig. 4 (starts near white)."""
    start = {"edge": "#fdf3f3", "patch": "#f7f7f7", "isolation": "#f6f5fa", "fire": "#fffbe6"}[driver]
    return LinearSegmentedColormap.from_list(driver, [start] + palette(driver, 5 if driver != "fire" else 4))

# Biome colours (Okabe-Ito, colour-blind safe), shared by Figs. 3 and 5; Brazil drawn in black.
BIOME_COLORS = {"Amazon": "#009E73", "Caatinga": "#E69F00", "Cerrado": "#0072B2",
                "Atlantic Forest": "#56B4E9", "Pampa": "#D55E00", "Pantanal": "#CC79A7", "Brazil": "#111111"}
# Elsevier (PECON) print widths in mm: single 90, 1.5-column 140, double 190
MM = 1 / 25.4
