"""
revision_runs.py - extra Earth Engine exports requested by the reviewers that the
MapBiomas Degradation Module tables do not cover (MapBiomas Collection 11, 1986-2024).
See docs/gee_new_runs.md for the reviewer comment behind each run.

  G2  annual burned forest      R2 3.4, 6.2, 8.6   one task per year (1986-2024)
  G1  stable-forest exposure    R2 5.5, 7.1        one task per year (1986-2024)
  G4  small-patch noise         R2 2.3, 5.4        one task (1986, 2010, 2024)

All outputs are LONG CSVs on Google Drive (folder CONFIG["drive_folder"]) with
  year, biome (1 Amazonia, 2 Mata Atlantica, 3 Pantanal, 4 Cerrado, 5 Caatinga, 6 Pampa),
  run, driver, class_id, area_ha
Copy them to data/raw/col11/revision/ and run DEG_COLLECTION=col11 Rscript run_all.R
(scripts/11_revision_runs.R).

class_id conventions (same as the module tables / vegtype_tables.py):
  driver "reference"  class_id 0                    forest area (denominator)
  driver "edge"       class_id = upper bound (m)    EXCLUSIVE classes 30..1000
  driver "patch"      class_id = upper bound (ha)   EXCLUSIVE classes 5..100
  driver "fire"       class_id = number of fires    since 1985 (cumulative frequency;
                                                     module band = freq*100 + class, decoded)
  driver "isolation"  class_id = lower bound (m)    EXCLUSIVE classes 500..10000, s1000_t100
  driver "burned"     class_id 1 forest burned in year t, 2 any class burned in year t (G2)

Forest = LULC Col. 11 classes 3, 5, 6, 49 of the same year. Areas from
ee.Image.pixelArea() at 30 m, reduced per biome (biomas-2019-raster_old).

Colab: set PROJECT, paste the file in a cell and run. Start with INSPECT_ONLY = True:
it prints band names and a value histogram of the edge and fire assets, so the
band/year parsing and the edge units can be checked. Then set INSPECT_ONLY = False.
Re-running is safe: a run whose task description is READY/RUNNING/COMPLETED in the
recent task list is skipped.
"""
import re

import ee

# >>> settings <<<
PROJECT = "your-gee-cloud-project"
INSPECT_ONLY = True
# Inspected 3 Dec 2026: edge/fire have bands *_1985..*_2025, edge in metres (30, 60, ...),
# fire = frequency*100 + LULC class, patch band size_<y>, isolation band s1000_t100 present.
# The first export (3 Dec 2026) ran before the fire-decoding fix: G1 fire classes and G2
# were computed on the raw band (frequency*100 + class). G4 is unaffected. Re-run G2 and
# G1 only; the "_v2" suffix keeps the new task names distinct from the completed ones.
RUNS = ["G2", "G1"]
TAG = "_v2"
YEARS = list(range(1986, 2025))         # G1 and G2

PUB = "projects/mapbiomas-brazil/assets/DEGRADATION/COLLECTION-11"
CONFIG = {
    "lulc": "projects/mapbiomas-public/assets/brazil/lulc/collection11/"
            "mapbiomas_brazil_collection11_coverage_v3",
    "biomes": "projects/mapbiomas-workspace/AUXILIAR/biomas-2019-raster_old",
    # multi-band images, one band per year (band name contains the year)
    "edge": f"{PUB}/public/degradation_edge_area_col11_v1",
    "fire": f"{PUB}/public/degradation_fireFrequency_col11_v1",
    # one image per year, band 0 = native-vegetation patch size (ha)
    "patch": f"{PUB}/area/degradation_patch_size_col11_{{y}}_v1",
    # isolation 30 m maps (3-step pipeline), band of the main scenario
    "isolation": f"{PUB}/isolation/forest_isolation/degradation_forest_isolation_col11_{{y}}_v1",
    "isolation_band": "s1000_t100",
    "isolation_m": [500, 1000, 2000, 5000, 10000],   # codes 1..5 -> lower bound (m)
    "edge_m": [30, 60, 90, 120, 150, 300, 600, 1000],
    "patch_ha": [5, 10, 25, 50, 100],
    "fire_max": 40,
    "forest_classes": [3, 5, 6, 49],
    # G4: minimum mapping unit tests (patches smaller than this are dropped, ha)
    "g4_min_ha": [0, 0.5, 1],
    "g4_years": [1986, 2010, 2024],
    "scale": 30,
    "tile_scale": 4,
    "drive_folder": "PAPER-DEGRAD-COL11",
    "lookback_tasks": 3000,
}
COLS = ["year", "biome", "run", "driver", "class_id", "area_ha"]


# ---------------------------------------------------------------- inputs
def _band_for_year(asset, y):
    names = ee.Image(asset).bandNames().getInfo()
    hit = [b for b in names if re.search(rf"(?<!\d){y}(?!\d)", b)]
    if len(hit) != 1:
        raise ValueError(f"{asset}: {len(hit)} bands match {y}: {hit[:5]} (all: {names[:5]}...)")
    return ee.Image(asset).select(hit[0])


def forest(y):
    fc = CONFIG["forest_classes"]
    return (ee.Image(CONFIG["lulc"]).select(f"classification_{y}")
            .remap(fc, [1] * len(fc), 0).selfMask())


def edge(y):
    return _band_for_year(CONFIG["edge"], y)


def fire(y):
    """Number of years burned since 1985. The module band stores
    frequency * 100 + LULC class (e.g. 3 = forest never burned, 203 = forest burned twice),
    so the frequency is floor(value / 100); unburned or masked pixels -> 0."""
    return _band_for_year(CONFIG["fire"], y).divide(100).floor().unmask(0)


def patch(y):
    return ee.Image(CONFIG["patch"].format(y=y)).select(0)


def isolation(y):
    return ee.Image(CONFIG["isolation"].format(y=y)).select(CONFIG["isolation_band"])


def biomes():
    return ee.Image(CONFIG["biomes"]).select(0).rename("biome")


def region():
    return ee.Image(CONFIG["biomes"]).geometry()


# ---------------------------------------------------------------- reduction
def _area():
    return ee.Image.pixelArea().divide(1e4)


def _reduce(y, run, masks, zone=None):
    """masks: list of (driver, class_id, mask image). One pass, grouped by biome
    (and optionally by an extra zone band). Returns a FeatureCollection in COLS."""
    a = _area()
    img = ee.Image.cat([a.updateMask(m) for _, _, m in masks])
    n = len(masks)
    group_img = biomes() if zone is None else biomes().multiply(10).add(zone).rename("biome")
    st = img.addBands(group_img).reduceRegion(
        reducer=ee.Reducer.sum().repeat(n).group(n, "biome"),
        geometry=region(), scale=CONFIG["scale"], maxPixels=1e13,
        tileScale=CONFIG["tile_scale"])

    def feats(g):
        g = ee.Dictionary(g)
        sums = ee.List(g.get("sum"))
        return ee.List([ee.Feature(None, {"year": y, "biome": g.get("biome"), "run": run,
                                          "driver": d, "class_id": c, "area_ha": sums.get(k)})
                        for k, (d, c, _) in enumerate(masks)])
    return ee.FeatureCollection(ee.List(st.get("groups")).map(feats).flatten()) \
             .filter(ee.Filter.gt("area_ha", 0))


def _exclusive_upper(img, bounds):
    """(class_id, mask) for exclusive classes (prev, b]; first class is (0, b0]."""
    out, lo = [], 0
    for b in bounds:
        out.append((b, img.gt(lo).And(img.lte(b))))
        lo = b
    return out


def _driver_masks(y, base):
    """Exposure masks of the four drivers restricted to `base` (a 0/1 mask)."""
    m = [("reference", 0, base)]
    m += [("edge", c, k.And(base)) for c, k in _exclusive_upper(edge(y), CONFIG["edge_m"])]
    m += [("patch", c, k.And(base)) for c, k in _exclusive_upper(patch(y), CONFIG["patch_ha"])]
    f = fire(y)
    m += [("fire", k, f.eq(k).And(base)) for k in range(1, min(CONFIG["fire_max"], y - 1984) + 1)]
    iso = isolation(y).unmask(0)
    m += [("isolation", d, iso.eq(i + 1).And(base)) for i, d in enumerate(CONFIG["isolation_m"])]
    return m


# ---------------------------------------------------------------- runs
def g2_annual_burned(y):
    """Forest burned IN year t = fire frequency increased from t-1 to t."""
    burned = fire(y).gt(fire(y - 1)) if y > 1985 else fire(y).gt(0)
    f = forest(y).unmask(0)
    return _reduce(y, "G2", [("reference", 0, f),
                             ("burned", 1, burned.And(f)),
                             ("burned", 2, burned)])


_STABLE = None


def stable_forest():
    """Forest in EVERY year of YEARS (constant denominator)."""
    global _STABLE
    if _STABLE is None:
        _STABLE = ee.ImageCollection([forest(y).unmask(0) for y in YEARS]).min()
    return _STABLE


def g1_stable_forest(y):
    return _reduce(y, "G1", _driver_masks(y, stable_forest()))


# G4 DIAGNOSIS (11 Dec 2026): the first export (data/raw/col11/revision/g4_*.csv, Table S15)
# is NOT a valid MMU test. With MMU 0.5 and 1 ha the small-patch area is identical to MMU 0
# and the forest denominator drops by the same amount for 0.5 and 1 ha (Atlantic Forest 2024:
# -28.8 kha in both). So the module patch-size band has no values in (0, 1): patch sizes are
# stored as whole hectares (patches < 0.5 ha -> 0, 0.5-1 ha -> 1). Consequences:
#   * p.gte(0.5) and p.gte(1) keep exactly the same pixels (0.5-1 ha patches read as 1);
#   * patches read as 0 were never counted as small (p.gt(0) is false) even with MMU 0,
#     only removed from the denominator, so the baseline already ignores them.
# A sub-hectare test needs true patch areas (e.g. LSMetrics fragment counts, or
# connectedPixelCount on the 30 m native mask x pixelArea). Table S15 and the R2-2.3/R2-5.4
# answers are being redone from the LSMetrics counts (lsmetrics/COL11_FOR_PAPER).
def g4_small_patch_noise():
    out = []
    for y in CONFIG["g4_years"]:
        f, p = forest(y).unmask(0), patch(y)
        masks = []
        for mmu in CONFIG["g4_min_ha"]:
            keep = f.And(p.gte(mmu)) if mmu > 0 else f
            tag = int(round(mmu * 10))            # class_id prefix: MMU x10 (0, 5, 10)
            masks.append(("reference", tag * 1000, keep))
            masks += [("patch", tag * 1000 + c, k.And(keep))
                      for c, k in _exclusive_upper(p, CONFIG["patch_ha"])]
        out.append(_reduce(y, "G4", masks))
    return ee.FeatureCollection(out).flatten()


# ---------------------------------------------------------------- tasks
def _known_tasks():
    try:
        tl = ee.data.getTaskList()[:CONFIG["lookback_tasks"]]
    except Exception as e:  # noqa: BLE001
        print("could not read the task list, nothing will be skipped:", e)
        return set()
    return {t.get("description") for t in tl
            if t.get("state") in ("READY", "RUNNING", "COMPLETED", "PENDING")}


def _export(fc, name, known):
    if name in known:
        print("skip (task exists)", name)
        return None
    t = ee.batch.Export.table.toDrive(collection=fc, description=name,
                                      folder=CONFIG["drive_folder"], fileNamePrefix=name,
                                      fileFormat="CSV", selectors=COLS)
    t.start()
    print("started", name)
    return t


def plan(runs=None):
    """(name, builder) pairs; builders are called lazily."""
    runs = runs or RUNS
    jobs = []
    if "G2" in runs:
        jobs += [(f"g2_annual_burned_col11_{y}{TAG}", (lambda y=y: g2_annual_burned(y))) for y in YEARS]
    if "G1" in runs:
        jobs += [(f"g1_stable_forest_col11_{y}{TAG}", (lambda y=y: g1_stable_forest(y))) for y in YEARS]
    if "G4" in runs:
        jobs.append(("g4_small_patch_noise_col11", g4_small_patch_noise))
    return jobs


def run(runs=None):
    known = _known_tasks()
    return [t for name, build in plan(runs) if (t := _export(build(), name, known))]


def inspect():
    y = YEARS[-1]
    for k in ("edge", "fire"):
        names = ee.Image(CONFIG[k]).bandNames().getInfo()
        print(k, len(names), "bands:", names[:3], "...", names[-3:])
    print("patch", y, ee.Image(CONFIG["patch"].format(y=y)).bandNames().getInfo())
    print("isolation", y, ee.Image(CONFIG["isolation"].format(y=y)).bandNames().getInfo())
    # value distribution over a test box in the Atlantic Forest (fast)
    box = ee.Geometry.Rectangle([-48.5, -23.5, -47.5, -22.5])
    for k, img in (("edge", edge(y)), ("fire", fire(y))):
        h = img.updateMask(forest(y)).reduceRegion(ee.Reducer.frequencyHistogram(), box, 30,
                                                    maxPixels=1e9).getInfo()
        vals = sorted(list(h.values())[0].items(), key=lambda kv: float(kv[0]))
        print(k, y, "values (value: pixels):", vals[:15], "...")
    print("stable-forest check (should be > 0):",
          stable_forest().reduceRegion(ee.Reducer.sum(), box, 300).getInfo())


def main():
    ee.Initialize(project=PROJECT)
    if INSPECT_ONLY:
        inspect()
        # fire must be decoded: expect small integers (0, 1, 2, ...), not 3, 103, 203
        print("decoded fire check:", fire(YEARS[-1]).reduceRegion(
            ee.Reducer.frequencyHistogram(), ee.Geometry.Rectangle([-48.5, -23.5, -47.5, -22.5]),
            300).getInfo())
    else:
        run()


if __name__ == "__main__":
    main()
