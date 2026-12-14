"""
fig2_maps.py - rasters for the revised Figure 2 (maps of forest exposure, 2024, Col. 11).

Exports (Google Drive, folder PAPER-DEGRAD-COL11), all uint8 GeoTIFF in EPSG:4326:

  National maps, ~2 km cells (0.018 deg), one file per driver:
    fig2_national_<driver>_2024.tif   band 1 "cls"  : most frequent exposure class among the
                                                      exposed forest pixels of the cell (0 = none)
                                      band 2 "pct"  : % of the cell's forest exposed (any class)
                                      band 3 "biome": biome code (1 AMZ, 2 MA, 3 PAN, 4 CER, 5 CAA, 6 PAM)
  Insets, native 30 m, small boxes (same location idea as the submitted figure):
    fig2_inset_<driver>_2024.tif      band 1 "cls" (0 = forest not exposed, 255 = not forest)

Class codes (1 = first class of the legend):
  edge      1..8  = <=30, 31-60, 61-90, 91-120, 121-150, 151-300, 301-600, 601-1000 m
  patch     1..5  = <=5, 5-10, 10-25, 25-50, 50-100 ha (native-vegetation patch size)
  isolation 1..5  = 0.5-1, 1-2, 2-5, 5-10, >=10 km (scenario s1000_t100)
  fire      1..4  = 1, 2, 3, 4+ fires since 1985
Forest = LULC Col. 11 classes 3, 5, 6, 49 of 2024.

Colab: run inspect() first (band names, value histograms, size estimate), then export_all().
"""
import re
import ee

YEAR = 2024
PUB = "projects/mapbiomas-brazil/assets/DEGRADATION/COLLECTION-11"
CONFIG = {
    "lulc": "projects/mapbiomas-public/assets/brazil/lulc/collection11/"
            "mapbiomas_brazil_collection11_coverage_v3",
    "biomes": "projects/mapbiomas-workspace/AUXILIAR/biomas-2019-raster_old",
    "edge": f"{PUB}/public/degradation_edge_area_col11_v1",
    "fire": f"{PUB}/public/degradation_fireFrequency_col11_v1",
    "patch": f"{PUB}/area/degradation_patch_size_col11_{{y}}_v1",
    "isolation": f"{PUB}/isolation/forest_isolation/degradation_forest_isolation_col11_{{y}}_v1",
    "isolation_band": "s1000_t100",
    "edge_m": [30, 60, 90, 120, 150, 300, 600, 1000],
    "patch_ha": [5, 10, 25, 50, 100],
    "forest_classes": [3, 5, 6, 49],
    "drive_folder": "PAPER-DEGRAD-COL11",
    "national_deg": 0.018,                         # ~2 km
    "region": [-74.1, -34.0, -28.6, 5.4],          # Brazil bbox (W, S, E, N)
    # insets (W, S, E, N), ~25 x 20 km, same areas as the submitted Fig. 2
    "insets": {
        "edge":      [-55.80, -12.10, -55.57, -11.92],   # Amazon-Cerrado frontier, north MT
        "patch":     [-52.70, -29.75, -52.47, -29.57],   # Rio Grande do Sul (Atlantic Forest)
        "isolation": [-51.60, -23.40, -51.37, -23.22],   # north Parana
        "fire":      [-47.70, -10.60, -47.47, -10.42],   # Tocantins (Cerrado)
    },
    "tile_scale": 4,
}
DRIVERS = ["edge", "patch", "isolation", "fire"]


def _band_for_year(asset, y):
    names = ee.Image(asset).bandNames().getInfo()
    hit = [b for b in names if re.search(rf"(?<!\d){y}(?!\d)", b)]
    if len(hit) != 1:
        raise ValueError(f"{asset}: {len(hit)} bands match {y}: {hit[:5]}")
    return ee.Image(asset).select(hit[0])


def forest(y=YEAR):
    fc = CONFIG["forest_classes"]
    return (ee.Image(CONFIG["lulc"]).select(f"classification_{y}")
            .remap(fc, [1] * len(fc), 0).unmask(0))


def _bins_upper(img, bounds):
    """class k (1..n) for (b[k-1], b[k]]; 0 outside."""
    out, lo = ee.Image(0), 0
    for k, b in enumerate(bounds, start=1):
        out = out.where(img.gt(lo).And(img.lte(b)), k)
        lo = b
    return out


def classes(driver, y=YEAR):
    """uint8 class image (1..n), 0 = not exposed; restricted to forest."""
    f = forest(y)
    if driver == "edge":
        img = _bins_upper(_band_for_year(CONFIG["edge"], y), CONFIG["edge_m"])
    elif driver == "patch":
        p = ee.Image(CONFIG["patch"].format(y=y)).select(0)
        img = _bins_upper(p, CONFIG["patch_ha"])
    elif driver == "isolation":
        img = ee.Image(CONFIG["isolation"].format(y=y)).select(CONFIG["isolation_band"])
        img = img.where(img.gt(5), 0)
    elif driver == "fire":
        n = _band_for_year(CONFIG["fire"], y).divide(100).floor()
        img = n.min(4)
    else:
        raise ValueError(driver)
    return img.unmask(0).multiply(f).toUint8().rename("cls")


def national(driver, y=YEAR):
    """~2 km: modal class among exposed forest pixels, % forest exposed, biome."""
    proj = ee.Projection("EPSG:4326").scale(CONFIG["national_deg"], CONFIG["national_deg"])
    c = classes(driver, y)
    f = forest(y)
    native = ee.Image(CONFIG["lulc"]).select(f"classification_{y}").projection()
    mode = (c.selfMask().setDefaultProjection(native)
             .reduceResolution(ee.Reducer.mode(), maxPixels=65535).reproject(proj))
    exp_ = (c.gt(0).toFloat().setDefaultProjection(native)
             .reduceResolution(ee.Reducer.mean(), maxPixels=65535).reproject(proj))
    fm = (f.toFloat().setDefaultProjection(native)
            .reduceResolution(ee.Reducer.mean(), maxPixels=65535).reproject(proj))
    pct = exp_.divide(fm.max(1e-6)).multiply(100).round().min(100)
    biome = (ee.Image(CONFIG["biomes"]).select(0)
               .reduceResolution(ee.Reducer.mode(), maxPixels=65535).reproject(proj))
    return (ee.Image.cat([mode.unmask(0).rename("cls"),
                          pct.unmask(0).rename("pct"),
                          biome.unmask(0).rename("biome")]).toUint8())


def inset(driver, y=YEAR):
    c = classes(driver, y)
    return c.where(forest(y).eq(0), 255).toUint8()


def inspect(y=YEAR):
    """Band names, value histograms in a test box and output size estimate. Fast."""
    for k in ("edge", "fire"):
        names = ee.Image(CONFIG[k]).bandNames().getInfo()
        print(k, len(names), "bands:", names[:2], "...", names[-2:])
    print("patch", ee.Image(CONFIG["patch"].format(y=y)).bandNames().getInfo())
    print("isolation", ee.Image(CONFIG["isolation"].format(y=y)).bandNames().getInfo())
    box = ee.Geometry.Rectangle([-48.5, -23.5, -47.5, -22.5])
    raw = {
        "edge (m)": _band_for_year(CONFIG["edge"], y),
        "fire (decoded)": _band_for_year(CONFIG["fire"], y).divide(100).floor(),
        "isolation code": ee.Image(CONFIG["isolation"].format(y=y)).select(CONFIG["isolation_band"]),
    }
    f = forest(y).selfMask()
    for k, img in raw.items():
        h = img.updateMask(f).reduceRegion(ee.Reducer.frequencyHistogram(), box, 30,
                                           maxPixels=1e9).getInfo()
        vals = sorted(list(h.values())[0].items(), key=lambda kv: float(kv[0]))
        print(k, "values (value: pixels):", vals[:15])
    p = ee.Image(CONFIG["patch"].format(y=y)).select(0).updateMask(f)
    print("patch size (ha) percentiles:", p.reduceRegion(
        ee.Reducer.percentile([0, 5, 25, 50, 95]), box, 30, maxPixels=1e9).getInfo())
    for d in DRIVERS:
        h = classes(d, y).reduceRegion(ee.Reducer.frequencyHistogram(), box, 30,
                                       maxPixels=1e9).getInfo()
        print("class histogram", d, h)
    small = ee.Geometry.Rectangle([-48.5, -23.5, -48.0, -23.0])
    print("national test cell (edge):", national("edge", y).reduceRegion(
        ee.Reducer.frequencyHistogram(), small, None, ee.Projection("EPSG:4326").scale(
            CONFIG["national_deg"], CONFIG["national_deg"]), maxPixels=1e9).getInfo())
    W, S, E, N = CONFIG["region"]
    nx, ny = (E - W) / CONFIG["national_deg"], (N - S) / CONFIG["national_deg"]
    print(f"national grid {nx:.0f} x {ny:.0f} px x 3 bands (uint8) per driver")


def export_all(y=YEAR, drivers=DRIVERS):
    tasks = []
    W, S, E, N = CONFIG["region"]
    d = CONFIG["national_deg"]
    for drv in drivers:
        t = ee.batch.Export.image.toDrive(
            image=national(drv, y), description=f"fig2_national_{drv}_{y}",
            folder=CONFIG["drive_folder"], fileNamePrefix=f"fig2_national_{drv}_{y}",
            region=ee.Geometry.Rectangle([W, S, E, N], None, False),
            crs="EPSG:4326", crsTransform=[d, 0, W, 0, -d, N],
            maxPixels=1e10, fileFormat="GeoTIFF", formatOptions={"cloudOptimized": False})
        t.start(); tasks.append(t); print("started", t.config["description"])
        bb = CONFIG["insets"][drv]
        t = ee.batch.Export.image.toDrive(
            image=inset(drv, y), description=f"fig2_inset_{drv}_{y}",
            folder=CONFIG["drive_folder"], fileNamePrefix=f"fig2_inset_{drv}_{y}",
            region=ee.Geometry.Rectangle(bb, None, False), crs="EPSG:4326",
            scale=30, maxPixels=1e9, fileFormat="GeoTIFF")
        t.start(); tasks.append(t); print("started", t.config["description"])
    return tasks


def forest_fraction(y=YEAR):
    """~2 km: % of the cell covered by forest (0-100), to show forest that is not exposed."""
    proj = ee.Projection("EPSG:4326").scale(CONFIG["national_deg"], CONFIG["national_deg"])
    native = ee.Image(CONFIG["lulc"]).select(f"classification_{y}").projection()
    fm = (forest(y).toFloat().setDefaultProjection(native)
            .reduceResolution(ee.Reducer.mean(), maxPixels=65535).reproject(proj))
    return fm.multiply(100).round().unmask(0).toUint8().rename("forest_pct")


def export_forest(y=YEAR):
    """One extra national raster (same grid as fig2_national_*): fig2_national_forest_<y>.tif."""
    W, S, E, N = CONFIG["region"]
    d = CONFIG["national_deg"]
    t = ee.batch.Export.image.toDrive(
        image=forest_fraction(y), description=f"fig2_national_forest_{y}",
        folder=CONFIG["drive_folder"], fileNamePrefix=f"fig2_national_forest_{y}",
        region=ee.Geometry.Rectangle([W, S, E, N], None, False),
        crs="EPSG:4326", crsTransform=[d, 0, W, 0, -d, N],
        maxPixels=1e10, fileFormat="GeoTIFF", formatOptions={"cloudOptimized": False})
    t.start(); print("started", t.config["description"])
    return t


def fragment_density(y):
    """~2 km: number of native-vegetation fragments (>= 0.5 ha) per cell, counted fractionally.
    Each 30 m native pixel adds (pixel area / area of its patch), so a fragment adds exactly 1 in total,
    split among the cells it covers. Uses the Degradation Module patch-size product (ha, native vegetation),
    the same unit as the small-sized patch driver and the fragment counts (Fig. 1 / Table S4)."""
    proj = ee.Projection("EPSG:4326").scale(CONFIG["national_deg"], CONFIG["national_deg"])
    p = ee.Image(CONFIG["patch"].format(y=y)).select(0)
    native = ee.Image(CONFIG["lulc"]).select(f"classification_{y}").projection()
    w = (ee.Image.pixelArea().divide(1e4).divide(p).updateMask(p.gte(0.5))
           .setDefaultProjection(native))
    return (w.reduceResolution(ee.Reducer.sum(), maxPixels=65535).reproject(proj)
             .unmask(0).toFloat().rename(f"n_{y}"))


def export_fragments(y0=1986, y1=YEAR, agg=5):
    """fig_fragments_density_<y0>_<y1>[_<agg>x].tif: bands n_<y0>, n_<y1> (fragments per cell).
    agg=1 keeps the 2 km grid of Fig. 2 (~15 MB); agg=5 sums 5 x 5 cells into a ~10 km grid (< 1 MB),
    which is enough for a national hotspot map and small enough to download through the Drive connector."""
    W, S, E, N = CONFIG["region"]
    d = CONFIG["national_deg"] * agg
    img = ee.Image.cat([fragment_density(y0), fragment_density(y1)])
    if agg > 1:
        img = img.reduceResolution(ee.Reducer.sum(), maxPixels=65535).reproject(
            ee.Projection("EPSG:4326").scale(d, d))
    name = f"fig_fragments_density_{y0}_{y1}" + (f"_{agg}x" if agg > 1 else "")
    t = ee.batch.Export.image.toDrive(
        image=img.toFloat(), description=name,
        folder=CONFIG["drive_folder"], fileNamePrefix=name,
        region=ee.Geometry.Rectangle([W, S, E, N], None, False),
        crs="EPSG:4326", crsTransform=[d, 0, W, 0, -d, N],
        maxPixels=1e10, fileFormat="GeoTIFF", formatOptions={"cloudOptimized": False})
    t.start(); print("started", t.config["description"])
    return t


def status(tasks):
    for t in tasks:
        s = t.status()
        print(s["description"], s["state"], s.get("error_message", ""))
