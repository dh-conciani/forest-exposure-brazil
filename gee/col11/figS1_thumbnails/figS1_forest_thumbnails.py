"""
Supplementary Fig. S1 — annual forest maps of Brazil, 1986–2024 (MapBiomas Collection 11).

One thumbnail per year (forest = classes 3, 5, 6 and 49, in green, over a light
background inside Brazil), with the biome boundaries in black, assembled into a
6-column panel with the year above each map.

Run (local or Colab):
    pip install earthengine-api pillow requests
    earthengine authenticate          # or ee.Authenticate() in Colab
    python figS1_forest_thumbnails.py --project <your-gee-cloud-project>
    (or in Colab: set PROJECT below, paste the script in a cell and run it)

Output: figS1_forest_1986_2024.png (panel) and thumbs/forest_<year>.png.
"""
import argparse
import io
import os

import ee
import requests
from PIL import Image, ImageDraw, ImageFont

# >>> set your Earth Engine cloud project here (or pass --project) <<<
PROJECT = "your-gee-cloud-project"

CONFIG = {
    "lulc": "projects/mapbiomas-public/assets/brazil/lulc/collection11/"
            "mapbiomas_brazil_collection11_coverage_v3",
    # raster of IBGE (2019) biomes, same asset used by the Col. 11 isolation script
    "biomes": "projects/mapbiomas-workspace/AUXILIAR/biomas-2019-raster_old",
    "forest_classes": [3, 5, 6, 49],
    "years": list(range(1986, 2025)),
    "forest_color": "1f8d49",
    "background_color": "e5f5e0",   # non-forest inside Brazil
    "border_color": "000000",
    # IBGE (2019) biome polygons, drawn as black outlines
    "biome_polygons": "projects/mapbiomas-workspace/AUXILIAR/biomas-2019_old",
    "border_width_px": 1,            # outline width (pixels of the thumbnail grid)
    "thumb_px": 600,                 # longest side of each thumbnail
    "ncols": 6,
}

# Brazil bounding box (lon/lat)
REGION = [-74.2, -34.0, -28.6, 5.5]


def build_image(year, biomes, border):
    lulc = ee.Image(CONFIG["lulc"]).select(f"classification_{year}")
    forest = lulc.remap(CONFIG["forest_classes"],
                        [1] * len(CONFIG["forest_classes"]), 0)
    brazil = biomes.gt(0)

    bg = brazil.selfMask().visualize(palette=[CONFIG["background_color"]])
    fg = forest.selfMask().visualize(palette=[CONFIG["forest_color"]])
    ln = border.selfMask().visualize(palette=[CONFIG["border_color"]])
    return ee.ImageCollection([bg, fg, ln]).mosaic()


def biome_borders():
    fc = ee.FeatureCollection(CONFIG["biome_polygons"])
    return ee.Image().byte().paint(fc, 1, CONFIG["border_width_px"])


def fetch(img, path):
    url = img.getThumbURL({
        "region": ee.Geometry.Rectangle(REGION, None, False),
        "dimensions": CONFIG["thumb_px"],
        "format": "png",
        "crs": "EPSG:4326",
    })
    r = requests.get(url, timeout=300)
    r.raise_for_status()
    im = Image.open(io.BytesIO(r.content)).convert("RGBA")
    white = Image.new("RGBA", im.size, (255, 255, 255, 255))
    white.alpha_composite(im)
    white.convert("RGB").save(path)
    return path


def _font(px, bold=True):
    names = (["DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf"] if bold else
             ["DejaVuSans.ttf", "Arial.ttf", "arial.ttf"])
    dirs = ["", "/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/liberation/",
            "/Library/Fonts/", "C:/Windows/Fonts/"]
    for d in dirs:
        for n in names:
            try:
                return ImageFont.truetype(d + n, px)
            except OSError:
                pass
    try:
        return ImageFont.load_default(size=px)   # Pillow >= 10.1
    except TypeError:
        return ImageFont.load_default()


def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def draw_legend(draw, x0, y0, w, h):
    """Legend: forest, non-forest (inside Brazil), biome boundaries."""
    f = _font(int(h * 0.075), bold=False)
    ft = _font(int(h * 0.085))
    draw.text((x0, y0), "Legend", fill="black", font=ft)
    items = [("Forest (MapBiomas classes 3, 5, 6, 49)", "fill", CONFIG["forest_color"]),
             ("Non-forest (within Brazil)", "fill", CONFIG["background_color"]),
             ("Biome boundaries (IBGE 2019)", "line", CONFIG["border_color"])]
    sw = int(h * 0.11)
    y = y0 + int(h * 0.2)
    for label, kind, col in items:
        if kind == "fill":
            draw.rectangle([x0, y, x0 + sw, y + sw], fill=_hex(col), outline=(90, 90, 90), width=2)
        else:
            draw.line([x0, y + sw // 2, x0 + sw, y + sw // 2], fill=_hex(col), width=max(3, sw // 10))
        draw.text((x0 + int(sw * 1.4), y + int(sw * 0.1)), label, fill="black", font=f)
        y += int(sw * 1.7)


def panel(paths, years, out):
    thumbs = [Image.open(p).convert("RGB") for p in paths]
    w, h = thumbs[0].size
    label_h = int(h * 0.12)
    pad = int(w * 0.04)
    ncols = CONFIG["ncols"]
    n = len(thumbs)
    nrows = -(-n // ncols)
    free = nrows * ncols - n
    extra = 0 if free >= 2 else 1          # legend needs two free cells
    W = ncols * (w + pad) + pad
    H = (nrows + extra) * (h + label_h + pad) + pad
    canvas = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(canvas)
    font = _font(int(label_h * 0.75))
    for i, (t, y) in enumerate(zip(thumbs, years)):
        c, r = i % ncols, i // ncols
        x0 = pad + c * (w + pad)
        y0 = pad + r * (h + label_h + pad)
        draw.rectangle([x0, y0, x0 + w, y0 + label_h], fill=(235, 235, 235))
        tw = draw.textlength(str(y), font=font)
        bb = draw.textbbox((0, 0), str(y), font=font)
        draw.text((x0 + (w - tw) / 2, y0 + (label_h - (bb[3] - bb[1])) / 2 - bb[1]), str(y),
                  fill="black", font=font)
        canvas.paste(t, (x0, y0 + label_h))
    k = n + 1 if free >= 2 else nrows * ncols
    c, r = k % ncols, k // ncols
    draw_legend(draw, pad + c * (w + pad) + int(w * 0.05), pad + r * (h + label_h + pad) + label_h,
                2 * w, h)
    canvas.save(out, dpi=(300, 300))
    print("saved", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=PROJECT, help="GEE cloud project")
    ap.add_argument("--out", default="figS1_forest_1986_2024.png")
    a, _ = ap.parse_known_args()   # tolerates Colab/Jupyter argv

    ee.Initialize(project=a.project)
    os.makedirs("thumbs", exist_ok=True)
    biomes = ee.Image(CONFIG["biomes"]).selfMask()
    border = biome_borders()

    paths = []
    for y in CONFIG["years"]:
        p = f"thumbs/forest_{y}.png"
        if not os.path.exists(p):
            fetch(build_image(y, biomes, border), p)
            print("thumb", y)
        paths.append(p)
    panel(paths, CONFIG["years"], a.out)


if __name__ == "__main__":
    main()
