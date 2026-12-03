"""
Box 1 / Supplementary Table S12 (Collection 11): forest area exposed to each degradation
driver by IBGE vegetation type, IBGE "Regioes Fitoecologicas e Outras Areas", 2026
technical revision (VG_REG_FITO_2026, released 20 Mar 2026; adds Floresta Estacional
Sempre-Verde and Refugios Vegetacionais), in the same exclusive-class format as the
Col. 9 tables (data/raw/ibge_vegetation/area_<driver>_ibge_c9.csv).

Outputs (Google Drive, folder CONFIG["drive_folder"]), ONE TASK PER DRIVER x YEAR so that
no task gets near the 12 h limit:
  area_reference_ibge2026_c11_<y>  forest area                         class_id = 1
  area_edge_ibge2026_c11_<y>       distance to anthropogenic edge (m)  class_id = upper bound (30..1000)
  area_patch_ibge2026_c11_<y>      native-vegetation patch size (ha)   class_id = upper bound (5..100)
  area_firecount_ibge2026_c11_<y>  number of fires since 1985          class_id = count (1..)
  area_isolation_ibge2026_c11_<y>  isolation, main scenario            class_id = lower bound (km x 1000)
                                   (source >= 1000 ha, target <= 100 ha: band s1000_t100)
  ibge2026_vegetation_lookup       territory id -> IBGE class name (and the number of polygons)
Columns: territory (IBGE vegetation id), year, class_id, area (ha).
Copy all CSVs to data/raw/ibge_vegetation/col11/ and run DEG_COLLECTION=col11 Rscript run_all.R
(scripts/07_forest_type_ranking.R binds the per-year files).

Forest = MapBiomas LULC Col. 11 classes 3, 5, 6, 49 of the same year; areas with
ee.Image.pixelArea() at 30 m. Isolation comes from the 30 m maps of the 3-step pipeline
(gee/col11/isolation_3step, ImageCollection isolation/forest_isolation).

Colab: run_vegtype_tables_colab.ipynb (same folder), or set PROJECT below, paste the file
in a cell and run it. Order:
  1. INSPECT_ONLY = True  -> prints the asset structure, a value histogram of the edge and
     fire bands, the IBGE fields and class names, and checks every input for every year.
  2. INSPECT_ONLY = False -> starts the exports (skips tasks already running/completed).
"""
import re
import ee

# >>> settings <<<
PROJECT = "your-gee-cloud-project"
INSPECT_ONLY = True            # True: only inspect/check inputs; False: start exports
DRIVERS = ["reference", "edge", "patch", "firecount", "isolation"]

PUB = "projects/mapbiomas-brazil/assets/DEGRADATION/COLLECTION-11"
CONFIG = {
    "lulc": "projects/mapbiomas-public/assets/brazil/lulc/collection11/"
            "mapbiomas_brazil_collection11_coverage_v3",
    # IBGE phytoecological regions, 2026 revision (FeatureCollection)
    "ibge_veg": "projects/earthengine-legacy/assets/users/dh-conciani/VG_REG_FITO_2026",
    # attribute holding the class name. "auto" = the text field whose values include
    # "Floresta Ombrofila/Ombrófila ..." (the 2019 layer used "legenda_1").
    "veg_field": "auto",
    # one multi-band image, one band per year (band name contains the year)
    "edge": f"{PUB}/public/degradation_edge_area_col11_v1",
    "fire": f"{PUB}/public/degradation_fireFrequency_col11_v1",
    # one image per year, band 0 = patch size (ha)
    "patch": f"{PUB}/area/degradation_patch_size_col11_{{y}}_v1",
    # isolation 30 m maps (isolation_3step step 2); value 1..5 = distance class
    "isolation": f"{PUB}/isolation/forest_isolation/degradation_forest_isolation_col11_{{y}}_v1",
    "isolation_band": "s1000_t100",          # main scenario: source >= 1000 ha, target <= 100 ha
    "isolation_km": [0.5, 1, 2, 5, 10],      # lower bound of codes 1..5 (isolation3.Config.distances)
    "edge_m": [30, 60, 90, 120, 150, 300, 600, 1000],
    "patch_ha": [5, 10, 25, 50, 100],
    "years": [2010, 2024],                   # ranking year + sensitivity year
    "forest_classes": [3, 5, 6, 49],
    "scale": 30,
    "tile_scale": 4,
    "drive_folder": "PAPER-DEGRAD-COL11",
}


# ---------------------------------------------------------------- helpers
def _band_for_year(asset, y):
    """Band of a multi-band asset whose name contains the year (e.g. 'edge_area_2024')."""
    names = ee.Image(asset).bandNames().getInfo()
    hit = [b for b in names if re.search(rf"(?<!\d){y}(?!\d)", b)]
    if len(hit) > 1:   # e.g. 'fire_1985_2024': prefer the band that ENDS with the year
        end = [b for b in hit if re.search(rf"(?<!\d){y}$", b)]
        hit = end if len(end) == 1 else hit
    if len(hit) != 1:
        raise ValueError(f"{asset}: {len(hit)} bands match {y}: {hit[:5]} (all: {names[:5]}...)")
    return ee.Image(asset).select(hit[0])


def _bin_upper(img, bounds):
    """value -> smallest upper bound >= value (exclusive classes), masked above max."""
    out = ee.Image(0)
    for b in reversed(bounds):
        out = out.where(img.lte(b), b)
    return out.updateMask(img.gt(0).And(img.lte(bounds[-1]))).toInt()


def _forest(y):
    lulc = ee.Image(CONFIG["lulc"]).select(f"classification_{y}")
    fc = CONFIG["forest_classes"]
    return lulc.remap(fc, [1] * len(fc), 0).selfMask()


def _classed(driver, y):
    f = _forest(y)
    if driver == "reference":
        return f
    if driver == "edge":
        return _bin_upper(_band_for_year(CONFIG["edge"], y), CONFIG["edge_m"]).updateMask(f)
    if driver == "patch":
        img = ee.Image(CONFIG["patch"].format(y=y)).select(0)
        return _bin_upper(img, CONFIG["patch_ha"]).updateMask(f)
    if driver == "firecount":
        return _band_for_year(CONFIG["fire"], y).toInt().selfMask().updateMask(f)
    if driver == "isolation":   # codes 1..N -> lower bound in km (x1000 to keep integers)
        codes = list(range(1, len(CONFIG["isolation_km"]) + 1))
        km1000 = [int(k * 1000) for k in CONFIG["isolation_km"]]
        img = ee.Image(CONFIG["isolation"].format(y=y)).select(CONFIG["isolation_band"])
        return img.remap(codes, km1000).selfMask().updateMask(f)
    raise ValueError(driver)


def _resolve_veg_field(fc):
    """CONFIG['veg_field'], or (auto) the text field whose values contain 'Floresta Ombr'."""
    if CONFIG["veg_field"] != "auto":
        return CONFIG["veg_field"]
    first = fc.first().toDictionary().getInfo()
    for k, v in first.items():
        if not isinstance(v, str):
            continue
        vals = fc.aggregate_array(k).distinct().getInfo()
        if any(re.search(r"Floresta\s+Ombr", str(x)) for x in vals) and len(vals) < 60:
            print(f"veg_field = '{k}' ({len(vals)} classes)")
            CONFIG["veg_field"] = k
            return k
    raise ValueError("No IBGE field with 'Floresta Ombrófila ...' values; set CONFIG['veg_field'] "
                     f"to one of {list(first)}")


def _veg():
    """IBGE polygons -> integer raster; ids follow the sorted list of class names."""
    fc = ee.FeatureCollection(CONFIG["ibge_veg"])
    field = _resolve_veg_field(fc)
    names = fc.aggregate_array(field).distinct().sort()
    ids = ee.List.sequence(1, names.size())
    coded = fc.map(lambda f: f.set("veg_id", ids.get(names.indexOf(f.get(field)))))
    img = coded.reduceToImage(["veg_id"], ee.Reducer.first()).toInt().rename("territory")
    lookup = ee.FeatureCollection(ids.map(lambda i: ee.Feature(None, {
        "id_class": i, "legenda_1": names.get(ee.Number(i).subtract(1)),
        "n_polygons": fc.filter(ee.Filter.eq(field, names.get(ee.Number(i).subtract(1)))).size()})))
    return img, lookup, fc.geometry().bounds()


def _table(driver, y, terr, region):
    cls = _classed(driver, y).rename("class_id")
    area = ee.Image.pixelArea().divide(1e4).rename("area")
    stats = area.addBands(cls).addBands(terr).reduceRegion(
        reducer=ee.Reducer.sum().group(1, "class_id").group(1, "territory"),
        geometry=region, scale=CONFIG["scale"], maxPixels=1e13, tileScale=CONFIG["tile_scale"])

    def per_terr(t):
        t = ee.Dictionary(t)
        return ee.FeatureCollection(ee.List(t.get("groups")).map(lambda g: ee.Feature(None, {
            "territory": t.get("territory"), "year": y,
            "class_id": ee.Dictionary(g).get("class_id"), "area": ee.Dictionary(g).get("sum")})))
    return ee.FeatureCollection(ee.List(stats.get("groups")).map(per_terr)).flatten()


def _exists(asset_id):
    try:
        ee.data.getAsset(asset_id)
        return True
    except ee.EEException:
        return False


def _task_states():
    """description -> latest state of the tasks of this project (to skip duplicates)."""
    out = {}
    for t in ee.data.getTaskList():
        out.setdefault(t.get("description"), t.get("state"))
    return out


# ---------------------------------------------------------------- entry points
def check_inputs(drivers=None, years=None):
    """Fail fast: every input asset / band exists for every driver x year. Returns problems."""
    drivers, years = drivers or DRIVERS, years or CONFIG["years"]
    bad = []
    lulc_bands = ee.Image(CONFIG["lulc"]).bandNames().getInfo()
    for y in years:
        if f"classification_{y}" not in lulc_bands:
            bad.append(f"LULC: no band classification_{y}")
        for d in drivers:
            try:
                if d == "edge":
                    _band_for_year(CONFIG["edge"], y)
                elif d == "firecount":
                    _band_for_year(CONFIG["fire"], y)
                elif d == "patch" and not _exists(CONFIG["patch"].format(y=y)):
                    bad.append(f"patch {y}: asset not found {CONFIG['patch'].format(y=y)}")
                elif d == "isolation":
                    a = CONFIG["isolation"].format(y=y)
                    if not _exists(a):
                        bad.append(f"isolation {y}: asset not found {a}")
                    elif CONFIG["isolation_band"] not in ee.Image(a).bandNames().getInfo():
                        bad.append(f"isolation {y}: no band {CONFIG['isolation_band']}")
            except (ValueError, ee.EEException) as e:
                bad.append(f"{d} {y}: {e}")
    print("inputs OK" if not bad else "PROBLEMS:\n  " + "\n  ".join(bad))
    return bad


def inspect():
    """Print band names, value histograms (edge/fire/isolation) and IBGE fields/values."""
    y = CONFIG["years"][-1]
    for k in ("edge", "fire"):
        print(k, ee.Image(CONFIG[k]).bandNames().getInfo())
    print("patch", y, ee.Image(CONFIG["patch"].format(y=y)).bandNames().getInfo())
    iso = CONFIG["isolation"].format(y=y)
    if _exists(iso):
        img = ee.Image(iso)
        print("isolation", y, img.bandNames().getInfo(), "| values:", img.get("values").getInfo())
    else:
        print("isolation", y, "NOT FOUND:", iso)
    # value histograms over a test window (Paragominas/PA, mostly forest + edges + fire)
    win = ee.Geometry.Rectangle([-48.5, -3.5, -47.0, -2.5])
    for k, img in (("edge", _band_for_year(CONFIG["edge"], y)),
                   ("fire", _band_for_year(CONFIG["fire"], y))):
        h = img.reduceRegion(ee.Reducer.frequencyHistogram(), win, 300, maxPixels=1e9).getInfo()
        print(f"{k} {y} histogram (300 m sample):", h)
    fc = ee.FeatureCollection(CONFIG["ibge_veg"])
    print("IBGE fields:", fc.first().propertyNames().getInfo(), "| n features:", fc.size().getInfo())
    try:
        f = _resolve_veg_field(fc)
        print(f, "values:", fc.aggregate_array(f).distinct().sort().getInfo())
    except ValueError as e:
        print(e)
    check_inputs()


def run(drivers=None, years=None):
    drivers, years = drivers or DRIVERS, years or CONFIG["years"]
    if check_inputs(drivers, years):
        raise SystemExit("Fix the inputs above (or drop that driver/year) before exporting.")
    terr, lookup, region = _veg()
    states = _task_states()
    jobs = [("ibge2026_vegetation_lookup", lookup, ["id_class", "legenda_1", "n_polygons"])]
    for d in drivers:
        for y in years:
            jobs.append((f"area_{d}_ibge2026_c11_{y}", _table(d, y, terr, region),
                         ["territory", "year", "class_id", "area"]))
    tasks = []
    for name, fc, cols in jobs:
        if states.get(name) in ("READY", "RUNNING", "COMPLETED"):
            print(f"skip {name} ({states[name]})")
            continue
        t = ee.batch.Export.table.toDrive(collection=fc, description=name,
                                          folder=CONFIG["drive_folder"], fileNamePrefix=name,
                                          fileFormat="CSV", selectors=cols)
        t.start(); tasks.append(t); print("started", name)
    return tasks


def status():
    """State of this script's tasks (by description)."""
    st = _task_states()
    for k in sorted(st):
        if k and (k.startswith("area_") and "ibge2026" in k or k.startswith("ibge2026")):
            print(f"{st[k]:10s} {k}")


def main():
    ee.Initialize(project=PROJECT)
    if INSPECT_ONLY:
        inspect()
    else:
        run()


if __name__ == "__main__":
    main()
