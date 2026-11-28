"""
Box 1 / Supplementary Table S12 (Collection 11): forest area exposed to each degradation
driver by IBGE vegetation type, IBGE "Regioes Fitoecologicas e Outras Areas", 2026
technical revision (VG_REG_FITO_2026, released 20 Mar 2026; adds Floresta Estacional
Sempre-Verde and Refugios Vegetacionais), in the same exclusive-class format as the
Col. 9 tables (data/raw/ibge_vegetation/area_<driver>_ibge_c9.csv).

Outputs (Google Drive, folder CONFIG["drive_folder"]):
  area_reference_ibge2026_c11  forest area                         class_id = 1
  area_edge_ibge2026_c11       distance to anthropogenic edge (m)  class_id = upper bound (30..1000)
  area_patch_ibge2026_c11      native-vegetation patch size (ha)   class_id = upper bound (5..100)
  area_firecount_ibge2026_c11  number of fires since 1985          class_id = count (1..)
  area_isolation_ibge2026_c11  isolation, main scenario            class_id = lower bound (km x 1000)
  ibge2026_vegetation_lookup   territory id -> IBGE class name (and the number of polygons)
Columns: territory (IBGE vegetation id), year, class_id, area (ha).
Copy the CSVs to data/raw/ibge_vegetation/col11/ and run DEG_COLLECTION=col11 Rscript run_all.R.

Forest = MapBiomas LULC Col. 11 classes 3, 5, 6, 49 of the same year; areas with
ee.Image.pixelArea() at 30 m.

Colab: set PROJECT below, paste the file in a cell and run it. First run with
INSPECT_ONLY = True to print the band names of the degradation assets and the
attribute fields of the IBGE layer, check CONFIG["veg_field"], then set it to False.
"""
import re
import ee

# >>> settings <<<
PROJECT = "your-gee-cloud-project"
INSPECT_ONLY = True            # True: only print asset structure; False: start exports
DRIVERS = ["reference", "edge", "patch", "firecount"]   # add "isolation" when it is ready

PUB = "projects/mapbiomas-brazil/assets/DEGRADATION/COLLECTION-11"
CONFIG = {
    "lulc": "projects/mapbiomas-public/assets/brazil/lulc/collection11/"
            "mapbiomas_brazil_collection11_coverage_v3",
    # IBGE phytoecological regions, 2026 revision (FeatureCollection)
    "ibge_veg": "projects/earthengine-legacy/assets/users/dh-conciani/VG_REG_FITO_2026",
    # attribute holding the class name; 2019 layer used "legenda_1" - CONFIRM with INSPECT_ONLY
    "veg_field": "legenda_1",
    # one multi-band image, one band per year (band name contains the year)
    "edge": f"{PUB}/public/degradation_edge_area_col11_v1",
    "fire": f"{PUB}/public/degradation_fireFrequency_col11_v1",
    # one image per year, band 0 = patch size (ha)
    "patch": f"{PUB}/area/degradation_patch_size_col11_{{y}}_v1",
    # isolation 30 m maps from the 3-step pipeline (still exporting); band of the main scenario
    "isolation": f"{PUB}/isolation/forest_isolation/degradation_forest_isolation_col11_{{y}}_v1",
    "isolation_band": "s1000_t100",
    "isolation_km": [0.5, 1, 2, 5, 10],      # codes 1..5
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


def _veg():
    """IBGE polygons -> integer raster; ids follow the sorted list of class names."""
    fc = ee.FeatureCollection(CONFIG["ibge_veg"])
    names = fc.aggregate_array(CONFIG["veg_field"]).distinct().sort()
    ids = ee.List.sequence(1, names.size())
    coded = fc.map(lambda f: f.set("veg_id", ids.get(names.indexOf(f.get(CONFIG["veg_field"])))))
    img = coded.reduceToImage(["veg_id"], ee.Reducer.first()).toInt().rename("territory")
    lookup = ee.FeatureCollection(ids.map(lambda i: ee.Feature(None, {
        "id_class": i, "legenda_1": names.get(ee.Number(i).subtract(1)),
        "n_polygons": fc.filter(ee.Filter.eq(CONFIG["veg_field"],
                                             names.get(ee.Number(i).subtract(1)))).size()})))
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


# ---------------------------------------------------------------- entry points
def inspect():
    """Print band names of the driver assets and the IBGE attribute fields/values."""
    for k in ("edge", "fire"):
        print(k, ee.Image(CONFIG[k]).bandNames().getInfo())
    y = CONFIG["years"][-1]
    print("patch", y, ee.Image(CONFIG["patch"].format(y=y)).bandNames().getInfo())
    fc = ee.FeatureCollection(CONFIG["ibge_veg"])
    print("IBGE fields:", fc.first().propertyNames().getInfo())
    print("IBGE n features:", fc.size().getInfo())
    try:
        print(CONFIG["veg_field"], "values:",
              fc.aggregate_array(CONFIG["veg_field"]).distinct().sort().getInfo())
    except ee.EEException as e:
        print("veg_field not found - set CONFIG['veg_field'] to one of the fields above.", e)


def run(drivers=None):
    terr, lookup, region = _veg()
    tasks = []
    t = ee.batch.Export.table.toDrive(collection=lookup, description="ibge2026_vegetation_lookup",
                                      folder=CONFIG["drive_folder"],
                                      fileNamePrefix="ibge2026_vegetation_lookup", fileFormat="CSV",
                                      selectors=["id_class", "legenda_1", "n_polygons"])
    t.start(); tasks.append(t); print("started ibge2026_vegetation_lookup")
    for d in drivers or DRIVERS:
        fc = ee.FeatureCollection([_table(d, y, terr, region) for y in CONFIG["years"]]).flatten()
        name = f"area_{d}_ibge2026_c11"
        t = ee.batch.Export.table.toDrive(collection=fc, description=name,
                                          folder=CONFIG["drive_folder"], fileNamePrefix=name,
                                          fileFormat="CSV",
                                          selectors=["territory", "year", "class_id", "area"])
        t.start(); tasks.append(t); print("started", name)
    return tasks


def main():
    ee.Initialize(project=PROJECT)
    if INSPECT_ONLY:
        inspect()
    else:
        run()


if __name__ == "__main__":
    main()
