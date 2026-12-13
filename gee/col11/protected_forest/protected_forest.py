"""Forest under formal protection (R2 8.8) - MapBiomas Collection 11.

Protected = union of Conservation Units WITHOUT APAs (CNUC 2026) and Indigenous Lands
(FUNAI 2026), each pixel counted once (no double counting of UC/TI overlaps).
Same territory layers as the MapBiomas platform (plataforma.mapbiomas.org).

One Export.table task -> Drive/<drive_folder>/protected_forest_col11_<year>.csv,
one row per biome, areas in hectares. `summarise()` adds the Brazil row and the percentages.

Pixels are assigned by centre (`paint` reprojected to the 30 m LULC grid), so a pixel
inside two polygons counts once in the union.
"""
from __future__ import annotations

import dataclasses
import time

import ee

APA = "Área de Proteção Ambiental"
# The CNUC asset stores accents as U+FFFD ("�rea de Prote��o Ambiental"), so APAs are matched
# by the ASCII suffix: "Ambiental" ends only the APA category in CNUC.
APA_SUFFIX = "Ambiental"


def _is_apa(field):
    return ee.Filter.stringEndsWith(field, APA_SUFFIX)


@dataclasses.dataclass
class Config:
    year: int = 2024
    forest_classes: tuple = (3, 5, 6, 49)
    # reference only (not the paper's denominator)
    native_classes: tuple = (3, 4, 5, 6, 49, 11, 12, 32, 29, 50)
    lulc_asset: str = (
        "projects/mapbiomas-public/assets/brazil/lulc/collection11/"
        "mapbiomas_brazil_collection11_coverage_v3"
    )
    uc_asset: str = (
        "projects/mapbiomas-territories/assets/PLATFORM/demo/mapbiomas/brazil/territories/"
        "UNIDADES_DE_CONSERVACAO_XNUC_2026_8DCD0C0B/ea04ccaf-0ff1-445a-9a29-a551015b0868"
    )
    ti_asset: str = (
        "projects/mapbiomas-territories/assets/PLATFORM/demo/mapbiomas/brazil/territories/"
        "TERRAS_INDIGENAS_FUNAI_2026_F7F13F79/8b94c232-c551-4dd1-ac0c-2b40145db021"
    )
    biome_asset: str = "projects/mapbiomas-territories/assets/TERRITORIES/BRAZIL/WORKSPACE/BIOMES/BIOMES_v4"
    uc_category_field: str = "CATEGORIA"
    drive_folder: str = "PAPER-DEGRAD-COL11"
    tile_scale: int = 16

    @property
    def description(self) -> str:
        return f"protected_forest_col11_{self.year}"


def _mask(classes, img):
    classes = list(classes)
    return img.remap(classes, [1] * len(classes), 0).eq(1)


def _paint(fc, proj):
    return ee.Image(0).byte().paint(fc, 1).reproject(proj).eq(1)


def inputs(cfg: Config):
    cover = ee.Image(cfg.lulc_asset).select(f"classification_{cfg.year}")
    uc_all = ee.FeatureCollection(cfg.uc_asset)
    uc = uc_all.filter(_is_apa(cfg.uc_category_field).Not())
    ti = ee.FeatureCollection(cfg.ti_asset)
    biomes = ee.FeatureCollection(cfg.biome_asset)
    return cover, uc_all, uc, ti, biomes


def check_inputs(cfg: Config) -> dict:
    """Small getInfo calls only. Expected (Dec 2026): 3247 UCs, 535 APAs, 650 TIs, 6 biomes."""
    cover, uc_all, uc, ti, biomes = inputs(cfg)
    info = ee.Dictionary({
        "lulc_band": cover.bandNames(),
        "n_uc_all": uc_all.size(),
        "n_apa": uc_all.filter(_is_apa(cfg.uc_category_field)).size(),
        "n_uc_without_apa": uc.size(),
        "n_ti": ti.size(),
        "n_biomes": biomes.size(),
        "biome_properties": ee.Feature(biomes.first()).propertyNames(),
        "uc_categories": uc_all.aggregate_histogram(cfg.uc_category_field),
    }).getInfo()
    for k, v in info.items():
        print(f"{k}: {v}")
    if info["n_apa"] == 0:
        raise ValueError(f"No APA found in field {cfg.uc_category_field!r}; check the category names above.")
    return info


def build(cfg: Config) -> ee.FeatureCollection:
    cover, uc_all, uc, ti, biomes = inputs(cfg)
    proj = cover.projection()
    forest = _mask(cfg.forest_classes, cover)
    native = _mask(cfg.native_classes, cover)
    m_uc = _paint(uc, proj)          # UCs without APA
    m_uc_all = _paint(uc_all, proj)  # all UCs (reference)
    m_ti = _paint(ti, proj)
    m_union = m_uc.Or(m_ti)
    m_overlap = m_uc.And(m_ti)
    ha = ee.Image.pixelArea().divide(1e4)

    def band(mask, name):
        return ha.updateMask(mask).rename(name)

    stack = ee.Image.cat([
        band(forest, "forest_total"),
        band(forest.And(m_union), "forest_union"),
        band(forest.And(m_uc), "forest_uc"),
        band(forest.And(m_ti), "forest_ti"),
        band(forest.And(m_overlap), "forest_overlap"),
        band(forest.And(m_uc_all.Or(m_ti)), "forest_union_with_apa"),
        band(native, "native_total"),
        band(native.And(m_union), "native_union"),
        band(m_union, "area_union"),
        band(m_uc, "area_uc"),
        band(m_ti, "area_ti"),
        band(m_overlap, "area_overlap"),
    ]).unmask(0)

    return stack.reduceRegions(
        collection=biomes, reducer=ee.Reducer.sum(), scale=30, tileScale=cfg.tile_scale
    ).map(lambda f: ee.Feature(None, f.toDictionary()).set("year", cfg.year))


def export(cfg: Config) -> ee.batch.Task:
    task = ee.batch.Export.table.toDrive(
        collection=build(cfg),
        description=cfg.description,
        folder=cfg.drive_folder,
        fileNamePrefix=cfg.description,
        fileFormat="CSV",
    )
    task.start()
    print("started", cfg.description, task.id)
    return task


def wait(task: ee.batch.Task, poll_seconds: int = 60) -> dict:
    while True:
        st = task.status()
        if st["state"] in ("COMPLETED", "FAILED", "CANCELLED"):
            print(st["state"], st.get("error_message", ""))
            return st
        print(time.strftime("%H:%M:%S"), st["state"])
        time.sleep(poll_seconds)


AREA_COLS = [
    "forest_total", "forest_union", "forest_uc", "forest_ti", "forest_overlap",
    "forest_union_with_apa", "native_total", "native_union",
    "area_union", "area_uc", "area_ti", "area_overlap",
]


def summarise(csv_path: str, biome_name_col: str | None = None):
    """Read the exported CSV, add the Brazil row and percentages. Returns a pandas DataFrame."""
    import pandas as pd

    df = pd.read_csv(csv_path)
    if biome_name_col is None:
        cand = [c for c in df.columns if c not in AREA_COLS + ["system:index", ".geo", "year"]
                and not pd.api.types.is_numeric_dtype(df[c])]
        biome_name_col = cand[0] if cand else "system:index"
    out = df[[biome_name_col] + AREA_COLS].rename(columns={biome_name_col: "biome"})
    total = out[AREA_COLS].sum()
    out.loc[len(out)] = ["Brasil"] + total.tolist()
    out["pct_forest_protected"] = 100 * out.forest_union / out.forest_total
    out["pct_forest_uc"] = 100 * out.forest_uc / out.forest_total
    out["pct_forest_ti"] = 100 * out.forest_ti / out.forest_total
    out["pct_forest_overlap"] = 100 * out.forest_overlap / out.forest_total
    out["pct_forest_protected_with_apa"] = 100 * out.forest_union_with_apa / out.forest_total
    out["pct_native_protected"] = 100 * out.native_union / out.native_total
    # consistency: union = uc + ti - overlap
    err = (out.forest_uc + out.forest_ti - out.forest_overlap - out.forest_union).abs().max()
    print(f"max |uc + ti - overlap - union| = {err:.1f} ha")
    return out
