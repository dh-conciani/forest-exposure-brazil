# =============================================================================
# 11_revision_runs.R  ->  Tables S13-S16 (new)   [Collection 11 only]
#
# Reads the extra GEE exports of gee/col11/revision_runs/revision_runs.py
# (data/raw/col11/revision/*.csv, LONG: year, biome, run, driver, class_id, area_ha).
#   G2 annual burned forest     (R2 3.4, 6.2, 8.6)  -> tableS13_fire_annual (+ trends)
#   G1 stable-forest exposure   (R2 5.5, 7.1)       -> tableS14_stable_forest (+ trends)
#   G4 small-patch noise        (R2 2.3, 5.4)       -> tableS15_small_patch_mmu
#   G6 protected forests        (R2 8.8)            -> tableS16_protected
# Each block runs only if its CSVs exist, so the pipeline never breaks before the
# exports arrive. Table numbers are provisional (supplement numbering S1-S12 fixed
# on 28 Nov 2026; these follow).
# =============================================================================
source(here::here("R", "utils.R"))

dir_rev <- path_raw("col11", "revision")
files <- if (dir.exists(dir_rev)) list.files(dir_rev, pattern = "\\.csv$", full.names = TRUE) else character()

if (CFG$collection != "col11" || length(files) == 0) {
  message("11: no revision-run CSVs in data/raw/col11/revision/ (or not col11) - skipped.")
} else {
  rv <- purrr::map_dfr(files, readr::read_csv, show_col_types = FALSE,
                       col_types = readr::cols(.default = "d", run = "c", driver = "c"))
  # G6 groups by biome*10 + zone; all other runs by biome code
  rv <- rv |>
    mutate(zone = if_else(run == "G6", biome %% 10, NA_real_),
           biome = unname(biome_code[as.character(if_else(run == "G6", biome %/% 10, biome))]))
  if (anyNA(rv$biome)) stop("Unknown biome code in revision runs: check `biome_code` in R/utils.R")

  with_brazil <- function(x, ...) {
    bind_rows(x, x |> group_by(...) |> summarise(across(where(is.numeric), sum), .groups = "drop") |>
                mutate(biome = "Brazil"))
  }
  # exclusive classes -> cumulative exposure at the scenario threshold
  scenario_exposure <- function(x) {
    s <- CFG$scenario
    x |> group_by(across(any_of(c("biome", "year", "zone")))) |>
      summarise(forest_ha = sum(area_ha[driver == "reference"]),
                edge_ha   = sum(area_ha[driver == "edge" & class_id <= s$edge]),
                patch_ha  = sum(area_ha[driver == "patch" & class_id <= s$patch]),
                fire_ha   = sum(area_ha[driver == "fire" & class_id >= s$fire]),
                isolation_ha = sum(area_ha[driver == "isolation" & class_id >= s$isolation * 1000]),
                .groups = "drop")
  }
  trends <- function(x, value_cols) {
    x |> tidyr::pivot_longer(all_of(value_cols), names_to = "metric", values_to = "value") |>
      group_by(biome, metric) |> group_modify(~ mk_sen(.x$year, .x$value)) |> ungroup()
  }

  # ---- G2: annual (non-cumulative) burned forest --------------------------------
  g2 <- rv |> filter(run == "G2")
  if (nrow(g2) > 0) {
    g2 <- g2 |> group_by(biome, year) |>
      summarise(forest_ha = sum(area_ha[driver == "reference"]),
                burned_forest_ha = sum(area_ha[driver == "burned" & class_id == 1]),
                burned_total_ha = sum(area_ha[driver == "burned" & class_id == 2]), .groups = "drop") |>
      with_brazil(year) |>
      mutate(pct_forest_burned = 100 * burned_forest_ha / forest_ha,
             forest_share_of_burned = 100 * burned_forest_ha / burned_total_ha)
    write_tab(g2, "tableS13_fire_annual")
    write_tab(trends(g2, c("pct_forest_burned", "burned_forest_ha")), "tableS13b_fire_annual_trends")
  }

  # ---- G1: exposure inside forest that is forest in every year ------------------
  g1 <- rv |> filter(run == "G1")
  if (nrow(g1) > 0) {
    g1 <- scenario_exposure(g1) |> with_brazil(year) |>
      mutate(pct_edge = 100 * edge_ha / forest_ha, pct_patch = 100 * patch_ha / forest_ha,
             pct_fire = 100 * fire_ha / forest_ha, pct_isolation = 100 * isolation_ha / forest_ha)
    write_tab(g1, "tableS14_stable_forest")
    write_tab(trends(g1, c("pct_edge", "pct_patch", "pct_fire", "pct_isolation")),
              "tableS14b_stable_forest_trends")
  }

  # ---- G4: small patches with a minimum mapping unit -----------------------------
  g4 <- rv |> filter(run == "G4")
  if (nrow(g4) > 0) {
    # class_id = MMU(ha) x 10 x 1000 + patch upper bound (ha)
    g4 <- g4 |> mutate(mmu_ha = (class_id %/% 1000) / 10, class_ha = class_id %% 1000) |>
      group_by(biome, year, mmu_ha) |>
      summarise(forest_ha = sum(area_ha[driver == "reference"]),
                small_ha = sum(area_ha[driver == "patch" & class_ha <= CFG$scenario$patch]),
                .groups = "drop") |>
      with_brazil(year, mmu_ha) |>
      mutate(pct_small = 100 * small_ha / forest_ha)
    write_tab(g4, "tableS15_small_patch_mmu")
  }

  # ---- G6: forest and exposure inside protected areas ----------------------------
  g6 <- rv |> filter(run == "G6")
  if (nrow(g6) > 0) {
    zone_lab <- c(`0` = "Unprotected", `1` = "Conservation unit", `2` = "Indigenous land",
                  `3` = "Both")
    g6 <- scenario_exposure(g6) |> mutate(zone = zone_lab[as.character(zone)]) |>
      with_brazil(year, zone) |>
      group_by(biome) |> mutate(pct_of_biome_forest = 100 * forest_ha / sum(forest_ha)) |> ungroup()
    write_tab(g6, "tableS16_protected")
  }
}
