# =============================================================================
# 13_protected_forest.R  ->  Table S11 (new)   [Collection 11 only]
#
# Addresses R2 8.8 (method, source and year of the share of protected forest).
# Input: GEE export gee/col11/protected_forest (Col. 11, 2024), one row per biome,
# areas in ha. Forest = classes 3, 5, 6, 49. Protected = Conservation Units
# without APAs (CNUC/MMA 2026) UNION Indigenous Lands (FUNAI 2026), each 30 m
# pixel counted once (overlaps not double counted).
# =============================================================================
source(here::here("R", "utils.R"))
if (CFG$collection != "col11") {
  message("13: protected forest exists only for col11.")
} else {
  p <- readr::read_csv(path_raw("col11", "protected", "protected_forest_col11_2024.csv"), show_col_types = FALSE)
  p$biome <- dplyr::recode(p$biome, "Amazônia" = "Amazon", "Mata Atlântica" = "Atlantic Forest")
  num <- setdiff(names(p), "biome")
  p <- dplyr::bind_rows(p, p |> dplyr::summarise(dplyr::across(dplyr::all_of(num), sum)) |> dplyr::mutate(biome = "Brazil"))
  stopifnot(all(abs(p$forest_uc + p$forest_ti - p$forest_overlap - p$forest_union) < 1))
  s11 <- p |>
    dplyr::transmute(
      biome,
      forest_total_Mha = forest_total / 1e6,
      forest_protected_Mha = forest_union / 1e6,
      pct_protected = 100 * forest_union / forest_total,
      pct_uc = 100 * forest_uc / forest_total,
      pct_ti = 100 * forest_ti / forest_total,
      pct_overlap = 100 * forest_overlap / forest_total,
      pct_protected_with_apa = 100 * forest_union_with_apa / forest_total,
      pct_native_protected = 100 * native_union / native_total,
      share_of_brazil_protected = 100 * forest_union / forest_union[biome == "Brazil"]
    ) |>
    dplyr::mutate(dplyr::across(where(is.numeric), \(x) round(x, 2)),
                  biome = factor(biome, levels = c("Brazil", CFG$biome_order))) |>
    dplyr::arrange(biome)
  write_tab(s11, "tableS11_protected_forest_2024")
}
