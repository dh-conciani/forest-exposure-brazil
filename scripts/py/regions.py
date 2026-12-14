"""Frontier regions drawn on the national maps (Box 1 Fig. 1a, Fig. 3a).
MATOPIBA: Cerrado part of the states of Maranhao, Tocantins, Piaui and Bahia (approximation of the official
  Embrapa delimitation, which uses the 31 Cerrado microregions of these states). States come from the IBGE
  municipal mesh (data/raw/boundaries/municipalities_MA_TO_PI_BA.geojson, from github.com/tbrugz/geodata-br),
  rasterized on the 2 km grid of Fig. 2 and intersected with the Cerrado (biome code 4).
Arc of Deforestation: no official polygon exists; drawn schematically (approximate location) along the
  southern and eastern edge of the Amazon, from eastern Para/Maranhao to Acre."""
import json, os, numpy as np
from PIL import Image, ImageDraw
import matplotlib.patheffects as pe

ARC = np.array([[-46.0, -4.6], [-48.3, -7.0], [-50.3, -9.6], [-52.8, -11.6], [-56.0, -12.2], [-59.5, -12.3],
                [-62.5, -11.8], [-65.2, -10.9], [-68.0, -10.6], [-71.0, -10.0]])

def matopiba_mask(root, bio, T):
    d = json.load(open(os.path.join(root, "data/raw/boundaries/municipalities_MA_TO_PI_BA.geojson")))
    H, W = bio.shape
    im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im)
    tocol = lambda x, y: ((x - T.c) / T.a, (y - T.f) / T.e)
    for f in d["features"]:
        g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            dr.polygon([tocol(x, y) for x, y in poly[0]], fill=1)
    return (np.array(im) > 0) & (bio == 4)

def draw_regions(ax, root, bio, T, fs=7, lw=1.0, arc=True, label_pos=None):
    m = matopiba_mask(root, bio, T)[::4, ::4].astype(float)
    H, W = bio.shape
    ext = [T.c, T.c + W * T.a, T.f + H * T.e, T.f]
    cs = ax.contour(m, levels=[0.5], colors="#111111", linewidths=lw, linestyles=[(0, (3, 1.5))], extent=ext,
                    origin="upper", zorder=4)
    cs.set_path_effects([pe.Stroke(linewidth=lw + 1.6, foreground="white"), pe.Normal()])
    lp = label_pos or {}
    halo = [pe.withStroke(linewidth=2.2, foreground="white")]
    x, y = lp.get("MATOPIBA", (-40.6, -3.4))
    ax.text(x, y, "MATOPIBA", fontsize=fs, fontweight="bold", ha="center", va="center", color="#111111",
            path_effects=halo, zorder=5)
    if arc:
        ln, = ax.plot(ARC[:, 0], ARC[:, 1], color="#111111", lw=lw, ls=(0, (1, 1.2)), zorder=4,
                      solid_capstyle="round")
        ln.set_path_effects([pe.Stroke(linewidth=lw + 1.6, foreground="white"), pe.Normal()])
        x, y = lp.get("Arc", (-60.5, -14.4))
        ax.text(x, y, "Arc of\nDeforestation", fontsize=fs, fontweight="bold", ha="center", va="center",
                color="#111111", path_effects=halo, zorder=5, linespacing=0.9)
