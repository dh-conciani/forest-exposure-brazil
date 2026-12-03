# =============================================================================
# 12_fragment_counts.R  ->  Figure S5, Tables S16 / S16b (new)   [Collection 11 only]
#
# Supporting (descriptive) evidence, NOT a fifth exposure driver.
# Number of forest fragments and the forest area they hold, by size class,
# biome and year. Used in the response to:
#   R2 5.4  (patches < 1 ha and < 0.5 ha)
#   R2 2.3  (sensitivity to very small patches / classification noise)
#   R2 9.1  (comparison with Ribeiro et al. 2009 and Vancine et al. 2024,
#            which report fragment counts and size distributions)
#   R1 17   (choice of patch-size thresholds)
# The point is the number/area contrast: most fragments are small but hold a
# small share of the forest, so the exposure metric (an AREA share) is not driven
# by the very large number of tiny fragments, while the counts show how the
# forest is being split up.
#
# Input: data/raw/col11/fragments/fragments_forest_size_class.csv, one row per
#   year, level (biome | country), territory_id, product, size_basis, size_class,
#   size_order, n_fragments, total_area_ha, n_fragments_forest, forest_area_ha.
# Fragments are NATIVE VEGETATION fragments (all native classes dissolved), the
# same unit used by the small-patch driver (02_fragmentation_patchSize.js):
# non-forest native vegetation is habitat, not matrix. size_class is the size of
# the native fragment. n_fragments_forest = fragments holding >= 1 forest pixel
# (classes 3, 5, 6, 49); forest_area_ha = forest area inside them. The figure and
# the forest tables use these two columns; n_fragments/total_area_ha (all native
# fragments) are kept as landscape context.
# territory_id: 1 = Brazil (country level), 2-7 = biomes in the order of
#   FEATURE_ID of the 11.1a statistics tables (checked against the reference
#   area of brazil-refined-biome-patch-11.1a.xlsx).
# Brazil is taken from the country-level run, not from the sum of biomes:
#   fragments crossing a biome border are counted once per biome, so the sum of
#   biomes has ~4% more fragments than the country run.
# Table numbers are provisional (S13-S15 are used by 11_revision_runs.R).
# =============================================================================
source(here::here("R", "utils.R"))

FRAG_FILE    <- path_raw("col11", "fragments", "fragments_forest_size_class.csv")
# produced on the LSMETRICS server by lsmetrics/COL11_FOR_PAPER (see its README)
FRAG_PRODUCT <- "col11_forest_paper"
# size class of the fragment part inside the biome (fragments cut at the biome border,
# as in the GEE exposure scripts); "whole_fragment" is the alternative
FRAG_SIZE_BASIS <- "inside_territory"
frag_territory <- c(`1` = "Brazil", `2` = "Amazon", `3` = "Caatinga", `4` = "Cerrado",
                    `5` = "Atlantic Forest", `6` = "Pampa", `7` = "Pantanal")
# coarse size groups used in the text and in Fig. S5 (bounds match the patch
# thresholds of the exposure metric: 5, 10, 50, 100 ha)
size_groups <- c("<1 ha", "1-5 ha", "5-50 ha", "50-100 ha", "100-1000 ha", ">1000 ha")
group_of <- function(size_order) {
  cut(size_order, c(0, 2, 3, 5, 6, 8, Inf), labels = size_groups)
}

if (CFG$collection != "col11" || !file.exists(FRAG_FILE)) {
  message("12: fragment counts exist only for col11 (", FRAG_FILE, ").")
} else {
  f <- read_csv(FRAG_FILE, show_col_types = FALSE) |>
    filter(product == FRAG_PRODUCT, size_basis == FRAG_SIZE_BASIS,
           year >= CFG$year_start, year <= CFG$year_end) |>
    mutate(biome = unname(frag_territory[as.character(territory_id)]))
  stopifnot(!anyNA(f$biome), all(c("n_fragments_forest", "forest_area_ha") %in% names(f)))
  # forest-bearing fragments drive every table/figure below; keep native totals aside
  f <- f |> rename(n_native = n_fragments, native_area_ha = total_area_ha,
                   n_fragments = n_fragments_forest, total_area_ha = forest_area_ha)
  f <- f |> mutate(biome = factor(biome, levels = c("Brazil", CFG$biome_order)),
                   size_group = group_of(size_order))

  # ---- Table S16: detailed size classes, first and last year ------------------
  s16 <- f |>
    filter(year %in% c(CFG$year_start, CFG$year_end)) |>
    group_by(biome, year) |>
    mutate(pct_fragments = 100 * n_fragments / sum(n_fragments),
           pct_area = 100 * total_area_ha / sum(total_area_ha)) |>
    ungroup() |>
    arrange(biome, year, size_order) |>
    select(biome, year, size_class, size_order, n_native, native_area_ha,
           n_fragments_forest = n_fragments, pct_fragments,
           forest_area_ha = total_area_ha, pct_area)
  write_tab(s16, "tableS16_fragments_size_class")

  # ---- Table S16b: annual totals, mean size and small-fragment shares ---------
  series <- f |>
    group_by(biome, year) |>
    summarise(n_fragments = sum(n_fragments), area_ha = sum(total_area_ha),
              n_lt1 = sum(n_fragments[size_order <= 2]), a_lt1 = sum(total_area_ha[size_order <= 2]),
              n_lt05 = sum(n_fragments[size_order == 1]), a_lt05 = sum(total_area_ha[size_order == 1]),
              n_le50 = sum(n_fragments[size_order <= 5]), a_le50 = sum(total_area_ha[size_order <= 5])) |>
    ungroup() |>
    mutate(mean_size_ha = area_ha / n_fragments,
           pct_n_lt1 = 100 * n_lt1 / n_fragments, pct_area_lt1 = 100 * a_lt1 / area_ha,
           pct_n_le50 = 100 * n_le50 / n_fragments, pct_area_le50 = 100 * a_le50 / area_ha,
           # share of the small-patch exposure (fragments <= 50 ha, scenario) held by
           # fragments < 1 ha / < 0.5 ha: upper bound of what an MMU would remove (R2 2.3, 5.4)
           pct_le50_area_in_lt1 = 100 * a_lt1 / a_le50,
           pct_le50_area_in_lt05 = 100 * a_lt05 / a_le50)
  tr <- series |> group_by(biome) |>
    group_modify(~ mk_sen(.x$year, .x$n_fragments)) |> ungroup()
  change <- series |> filter(year %in% c(CFG$year_start, CFG$year_end)) |>
    select(biome, year, n_fragments, area_ha, mean_size_ha) |>
    tidyr::pivot_wider(names_from = year, values_from = c(n_fragments, area_ha, mean_size_ha)) |>
    mutate(n_change_pct = 100 * (.data[[paste0("n_fragments_", CFG$year_end)]] /
                                 .data[[paste0("n_fragments_", CFG$year_start)]] - 1),
           area_change_pct = 100 * (.data[[paste0("area_ha_", CFG$year_end)]] /
                                    .data[[paste0("area_ha_", CFG$year_start)]] - 1)) |>
    left_join(tr, by = "biome")
  write_tab(series, "tableS16b_fragments_annual")
  write_tab(change, "tableS16c_fragments_change")

  # ---- Figure S5 ----------------------------------------------------------------
  # (a) number of fragments over time, indexed to the first year (=100)
  # (b) share of fragments vs share of forest area by size group, first vs last year
  pa <- series |> group_by(biome) |>
    mutate(index = 100 * n_fragments / n_fragments[year == CFG$year_start]) |>
    ggplot(aes(year, index, colour = biome)) +
    geom_hline(yintercept = 100, colour = "grey60", linewidth = 0.3) +
    geom_line(linewidth = 0.7) +
    scale_colour_manual(values = c("Brazil" = "black", setNames(seq_pal(6), CFG$biome_order)), name = NULL) +
    labs(x = NULL, y = paste0("Number of fragments (", CFG$year_start, " = 100)"), tag = "a") +
    theme_paper(9) + theme(legend.position = "right")

  grp <- f |> filter(year %in% c(CFG$year_start, CFG$year_end)) |>
    group_by(biome, year, size_group) |>
    summarise(n = sum(n_fragments), a = sum(total_area_ha)) |>
    group_by(biome, year) |>
    mutate(`% of fragments` = 100 * n / sum(n), `% of forest area` = 100 * a / sum(a)) |>
    ungroup() |>
    tidyr::pivot_longer(c(`% of fragments`, `% of forest area`), names_to = "measure", values_to = "pct") |>
    mutate(year = factor(year))
  pb <- ggplot(grp, aes(size_group, pct, fill = year)) +
    geom_col(position = position_dodge(width = 0.8), width = 0.75) +
    facet_grid(measure ~ biome, switch = "y") +
    scale_fill_manual(values = c("grey70", "#ae017e"), name = NULL) +
    labs(x = "Fragment size", y = NULL, tag = "b") +
    theme_paper(8) +
    theme(axis.text.x = element_text(angle = 45, hjust = 1), strip.placement = "outside")

  figS5 <- patchwork::wrap_plots(pa, pb, ncol = 1, heights = c(1, 1.6))
  save_fig(figS5, "figS5_fragments_size_class", width = 10, height = 7.5)

  print(change |> select(biome, starts_with("n_fragments"), n_change_pct, area_change_pct, starts_with("mean_size")))
  print(series |> filter(year == CFG$year_end) |>
          select(biome, pct_n_lt1, pct_area_lt1, pct_n_le50, pct_area_le50, pct_le50_area_in_lt1))
}
