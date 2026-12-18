# SUPERSEDED: the graphical abstract of the resubmitted paper is in graphical_abstract/
# (HTML source + render.sh). This script draws an earlier design and is kept as a record.
# =============================================================================
# 13_graphical_abstract.R  ->  Graphical abstract (revised)
#
# Results-oriented graphical abstract requested in review:
#   R1-05  "too generic, does not refer to Brazil ... something more focused on
#          the results per biome".
#   R1-06 / R2-10.1b  edge exposure drawn as a BAND INSIDE the forest margin (no
#          halo / volume); no fire <-> small-patch causal arrows; no "core forest";
#          forest loss shown separately from exposure.
#   R2-10.1  map + 1986-2024 trends by driver and biome + the four indicators
#          with their thresholds.
#
# Layout (left -> right):
#   (1) the four indicators and the scenario thresholds (schematic icons);
#   (2) Brazil's biomes, coloured by the change in forest area 1986-2024
#       (forest loss kept apart from exposure), plus 3 headline numbers;
#   (3) 1986-2024 trajectories of % forest exposed, biome x driver, at the
#       scenario thresholds (edge <= 150 m, patch <= 50 ha, isolation >= 5 km,
#       fire >= 1 since 1985).
# Isolation is drawn automatically when it is present in exposure_biome.csv;
# otherwise its column is shown as "pending".
#
# Inputs : data/derived/<col>/exposure_biome.csv (01_prepare_exposure.R)
#          outputs/<col>/tables/tableS3_trends_mannkendall_sen.csv (03_trends_rates.R)
#          data/raw/biome/biomes_ibge2019_simplified.gpkg  (IBGE 2019 biomes,
#            1:250 000, obtained through geobr v1.7.0 'biomes_2019_simplified',
#            reprojected to SIRGAS 2000 / Brazil Polyconic (EPSG:5880) and
#            simplified with a 3 km tolerance; coastal system removed)
# Output : outputs/<col>/figures/graphical_abstract.{png,pdf}
# =============================================================================
source(here::here("R", "utils.R"))
suppressPackageStartupMessages({ library(patchwork); library(sf) })

# ---- Style -------------------------------------------------------------------
FONT <- if ("Inter" %in% systemfonts::system_fonts()$family) "Inter" else "sans"
INK <- "#1F2A24"; INK2 <- "#5B6660"; RULE <- "#D9DED9"
FOREST <- "#3F7D4E"; MATRIX <- "#EDE6D3"
# one colour per driver (identity); every use is also labelled with the driver name
DRV_COL <- c("Edge area" = "#9C7A00", "Small-sized patches" = "#CC5FA0",
             "Habitat isolation" = "#2F5FA8", "Fire frequency" = "#C0311F")
DRV_LAB <- c("Edge area" = "Edge area", "Small-sized patches" = "Small patches",
             "Habitat isolation" = "Isolation", "Fire frequency" = "Fire")
DRV_RULE <- c("Edge area" = "≤ 150 m from an\nanthropogenic edge",
              "Small-sized patches" = "patch ≤ 50 ha",
              "Habitat isolation" = "patch ≤ 100 ha, ≥ 5 km\nfrom a patch ≥ 1000 ha",
              "Fire frequency" = "burned ≥ 1×\nsince 1985")
sc <- CFG$scenario
scen_thr <- c("Edge area" = sc$edge, "Small-sized patches" = sc$patch,
              "Habitat isolation" = sc$isolation, "Fire frequency" = sc$fire)

theme_void_ga <- function() theme_void(base_family = FONT) +
  theme(plot.margin = margin(2, 2, 2, 2))

# ---- Data --------------------------------------------------------------------
exposure <- read_csv(path_derived("exposure_biome.csv"), show_col_types = FALSE) |>
  filter(threshold == scen_thr[driver])
# isolation: main parameters only (source >= 1000 ha, target <= 100 ha), if present
if ("source_ha" %in% names(exposure)) {
  exposure <- exposure |> filter(is.na(source_ha) | (source_ha == CFG$isolation_source_ha &
                                                      target_ha == CFG$isolation_target_ha))
}
y0 <- CFG$year_start; y1 <- CFG$year_end
has_isol <- "Habitat isolation" %in% exposure$driver

br <- exposure |> filter(biome == "Brazil")
val <- function(d, b, y) br_or(d, b) |> filter(year == y) |> pull(pct_exposed)
br_or <- function(d, b) exposure |> filter(driver == d, biome == b)

forest_area <- exposure |> filter(driver == "Edge area") |>
  distinct(biome, year, area_forest_ha)
forest_chg <- forest_area |> filter(year %in% c(y0, y1)) |>
  tidyr::pivot_wider(names_from = year, values_from = area_forest_ha, names_prefix = "y") |>
  mutate(chg = 100 * (.data[[paste0("y", y1)]] / .data[[paste0("y", y0)]] - 1))

# Mann-Kendall counts (all thresholds, six biomes) from Table S3
trend_file <- path_tab("tableS3_trends_mannkendall_sen.csv")
n_inc <- n_tot <- NA
if (file.exists(trend_file)) {
  tr <- read_csv(trend_file, show_col_types = FALSE) |> filter(biome != "Brazil")
  n_inc <- sum(tr$trend == "increase", na.rm = TRUE); n_tot <- sum(tr$trend != "insufficient data", na.rm = TRUE)  # testable series only (Pantanal isolation >= 10 km is 0 in every year)
}

# ---- (1) Indicator icons -----------------------------------------------------
blob <- function(cx, cy, r, seed, amp = 0.12, n = 90) {
  set.seed(seed); th <- seq(0, 2 * pi, length.out = n + 1)[-(n + 1)]
  k <- sample(3:5, 1); ph <- runif(2, 0, 2 * pi)
  rr <- r * (1 + amp * sin(k * th + ph[1]) + amp / 2 * sin((k + 2) * th + ph[2]))
  tibble(x = cx + rr * cos(th), y = cy + rr * sin(th))
}
as_poly <- function(d) st_polygon(list(as.matrix(rbind(d, d[1, ]))))

icon_base <- function(drv) {
  ggplot() +
    annotate("rect", xmin = 0, xmax = 10, ymin = 0, ymax = 6, fill = MATRIX) +
    coord_equal(xlim = c(0, 10), ylim = c(-3.6, 6), expand = FALSE, clip = "off") +
    annotate("text", x = 0, y = -0.75, label = DRV_LAB[drv], hjust = 0, vjust = 1,
             family = FONT, fontface = "bold", size = 4.1, colour = DRV_COL[drv]) +
    annotate("text", x = 0, y = -1.95, label = DRV_RULE[drv], hjust = 0, vjust = 1,
             family = FONT, size = 3.05, colour = INK, lineheight = 0.95) +
    theme_void_ga()
}

icon_edge <- function() {
  yy <- seq(0, 6, length.out = 80)
  xb <- 6.3 + 0.45 * sin(yy * 1.3) + 0.25 * sin(yy * 3.1)
  forest <- tibble(x = c(0, xb, 0), y = c(0, yy, 6))
  band <- tibble(x = c(xb, rev(xb - 1.6)), y = c(yy, rev(yy)))
  icon_base("Edge area") +
    geom_polygon(data = forest, aes(x, y), fill = FOREST) +
    geom_polygon(data = band, aes(x, y), fill = DRV_COL["Edge area"], alpha = 0.85) +
    annotate("segment", x = xb[40] - 1.6, xend = xb[40], y = 3, yend = 3,
             colour = "white", linewidth = 0.5,
             arrow = arrow(ends = "both", length = unit(1.3, "mm"), type = "closed")) +
    annotate("text", x = 8.4, y = 3, label = "pasture /\ncropland", family = FONT,
             size = 2.6, colour = INK2, lineheight = 0.9)
}

icon_patch <- function() {
  p <- bind_rows(blob(2.2, 3.9, 1.0, 1) |> mutate(id = 1), blob(5.2, 2.0, 0.75, 2) |> mutate(id = 2),
                 blob(7.9, 4.1, 0.9, 3) |> mutate(id = 3), blob(4.6, 4.7, 0.45, 4) |> mutate(id = 4))
  icon_base("Small-sized patches") +
    geom_polygon(data = p, aes(x, y, group = id), fill = FOREST,
                 colour = DRV_COL["Small-sized patches"], linewidth = 1.1)
}

icon_isol <- function() {
  big <- blob(1.9, 3.0, 2.3, 7, amp = 0.08); small <- blob(8.4, 3.0, 0.7, 8)
  icon_base("Habitat isolation") +
    geom_polygon(data = big, aes(x, y), fill = FOREST) +
    geom_polygon(data = small, aes(x, y), fill = FOREST,
                 colour = DRV_COL["Habitat isolation"], linewidth = 1.1) +
    annotate("segment", x = 4.45, xend = 7.5, y = 3, yend = 3, linetype = "22",
             colour = DRV_COL["Habitat isolation"], linewidth = 0.7,
             arrow = arrow(ends = "both", length = unit(1.3, "mm"), type = "closed")) +
    annotate("text", x = 6.0, y = 3.55, label = "≥ 5 km", family = FONT, size = 2.8,
             colour = DRV_COL["Habitat isolation"], fontface = "bold")
}

icon_fire <- function() {
  f <- as_poly(blob(5, 3, 2.6, 11, amp = 0.07))
  burn <- st_intersection(f, as_poly(blob(7.6, 1.6, 2.3, 12)))
  burn_df <- as.data.frame(st_coordinates(burn))[, c("X", "Y")]
  names(burn_df) <- c("x", "y")
  icon_base("Fire frequency") +
    geom_polygon(data = as.data.frame(st_coordinates(f)), aes(X, Y), fill = FOREST) +
    geom_polygon(data = burn_df, aes(x, y), fill = DRV_COL["Fire frequency"], alpha = 0.9)
}

icons <- list(icon_edge(), icon_patch(), icon_isol(), icon_fire())

col_title <- function(txt, sub = NULL) {
  ggplot() + xlim(0, 1) + ylim(0, 1) +
    annotate("text", x = 0, y = 0.78, label = txt, hjust = 0, vjust = 1, family = FONT,
             fontface = "bold", size = 4.6, colour = INK) +
    { if (!is.null(sub)) annotate("text", x = 0, y = 0.2, label = sub, hjust = 0, vjust = 1,
                                   family = FONT, size = 3.1, colour = INK2) } +
    theme_void_ga()
}

# workflow in one line of boxes: data -> indicator maps -> biome statistics -> trends
process_strip <- function() {
  steps <- c("MapBiomas\nLULC + Fire\nCol. 11", "4 indicator\nmaps, 30 m,\nyearly",
             "% of forest\nexposed per\nbiome", "Trends\n(Mann–Kendall,\nSen)")
  d <- tibble(x = seq(0.5, by = 2.6, length.out = 4), lab = steps)
  ggplot(d) +
    annotate("segment", x = head(d$x, -1) + 1.12, xend = tail(d$x, -1) - 1.12, y = 0.5, yend = 0.5,
             colour = INK2, linewidth = 0.4, arrow = arrow(length = unit(1.4, "mm"), type = "closed")) +
    geom_label(aes(x, 0.5, label = lab), family = FONT, size = 2.45, lineheight = 0.9,
               colour = INK, fill = "#F6F7F5", label.size = 0, label.padding = unit(1.6, "mm")) +
    coord_cartesian(xlim = c(-0.7, 8.5), ylim = c(0, 1), clip = "off") +
    theme_void_ga()
}

p_ind <- col_title("1  Four indicators of exposure",
                   paste0("% of forest area exposed, each year ", y0, "–", y1)) /
  wrap_plots(icons, ncol = 2) /
  process_strip() +
  plot_layout(heights = c(0.13, 1, 0.3))

# ---- (2) Map + headline numbers ------------------------------------------------
biomes <- st_read(path_raw("biome", "biomes_ibge2019_simplified.gpkg"), quiet = TRUE) |>
  left_join(forest_chg |> select(biome, chg), by = "biome")
lab_pts <- tibble(
  biome = c("Amazon", "Caatinga", "Cerrado", "Atlantic Forest", "Pampa", "Pantanal"),
  # label anchors in EPSG:5880 (metres), placed by hand for legibility
  x = c(4300000, 6900000, 5750000, 6750000, 5150000, 4600000),
  y = c(9550000, 9300000, 8500000, 7500000, 6600000, 8000000)) |>
  left_join(forest_chg |> select(biome, chg), by = "biome") |>
  mutate(label = paste0(biome, "\n", sub("-", "−", sprintf("%+.0f%%", chg))))

p_map <- ggplot(biomes) +
  geom_sf(aes(fill = chg), colour = "white", linewidth = 0.35) +
  geom_label(data = lab_pts, aes(x, y, label = label), family = FONT, size = 2.75,
             lineheight = 0.9, colour = INK, fill = scales::alpha("white", 0.85),
             label.size = 0, label.padding = unit(1.2, "mm")) +
  scale_fill_gradient2(low = "#8C4A2F", mid = "#F2EFE6", high = "#3F7D4E", midpoint = 0,
                       limits = c(-25, 25), oob = scales::squish,
                       name = paste0("Change in forest area ", y0, "–", y1, " (%)"),
                       guide = guide_colourbar(title.position = "top", barheight = unit(2.2, "mm"),
                                               barwidth = unit(38, "mm"))) +
  coord_sf(datum = NA, expand = FALSE) +
  theme_void_ga() +
  theme(legend.position = "bottom", legend.title = element_text(size = 8, colour = INK2),
        legend.text = element_text(size = 7, colour = INK2))

hero <- function(big, small, col) {
  ggplot() + xlim(0, 1) + ylim(0, 1) +
    annotate("text", x = 0, y = 0.98, label = big, hjust = 0, vjust = 1, family = FONT,
             fontface = "bold", size = 6.6, colour = col) +
    annotate("text", x = 0, y = 0.5, label = small, hjust = 0, vjust = 1, family = FONT,
             size = 2.6, colour = INK, lineheight = 0.95) +
    theme_void_ga()
}
e0 <- val("Edge area", "Brazil", y0); e1 <- val("Edge area", "Brazil", y1)
f0 <- val("Fire frequency", "Brazil", y0); f1 <- val("Fire frequency", "Brazil", y1)
heroes <- hero(sprintf("%.1f%%", e1),
               sprintf("of Brazil's forest is\n≤ 150 m from an edge\n(%.1f%% in %d)", e0, y0),
               DRV_COL["Edge area"]) |
  hero(sprintf("%.1f%%", f1),
       sprintf("has burned at least\nonce since 1985\n(%.1f%% in %d)", f0, y0),
       DRV_COL["Fire frequency"]) |
  hero(if (is.na(n_inc)) "—" else paste0(n_inc, "/", n_tot),
       "biome × threshold series\nwith rising exposure\n(Mann–Kendall, BH p < 0.05)", INK)

br_chg <- forest_chg |> filter(biome == "Brazil")
p_mid <- col_title("2  Brazil, six biomes",
                   sprintf("Forest area %s%% (%.0f → %.0f Mha); exposure rose even where forest grew",
                           sub("-", "−", sprintf("%+.0f", br_chg$chg)), br_chg[[paste0("y", y0)]] / 1e6, br_chg[[paste0("y", y1)]] / 1e6)) /
  p_map / heroes + plot_layout(heights = c(0.13, 0.8, 0.22))

# ---- (3) Trend grid: biome x driver --------------------------------------------
drivers <- CFG$driver_order
grid_d <- exposure |> filter(biome != "Brazil") |>
  mutate(biome = factor(biome, levels = CFG$biome_order),
         driver = factor(driver, levels = drivers))
fmt_p <- function(v) ifelse(v < 10, sprintf("%.1f", v), sprintf("%.0f", v))
ends <- grid_d |> filter(year %in% c(y0, y1)) |>
  select(biome, driver, year, pct_exposed) |>
  tidyr::pivot_wider(names_from = year, values_from = pct_exposed, names_prefix = "y") |>
  mutate(lab = sprintf("%s → %s%%", fmt_p(.data[[paste0("y", y0)]]), fmt_p(.data[[paste0("y", y1)]])))

cell_plot <- function(drv) {
  d <- grid_d |> filter(driver == drv)
  ymax <- if (nrow(d)) max(d$pct_exposed) * 1.02 else 1
  head <- paste0(DRV_LAB[drv], "\n", c("Edge area" = "≤ 150 m", "Small-sized patches" = "≤ 50 ha",
                                       "Habitat isolation" = "≥ 5 km", "Fire frequency" = "≥ 1 fire")[drv])
  base <- ggplot() + labs(title = head) +
    theme_void_ga() +
    theme(plot.title = element_text(family = FONT, face = "bold", size = 9.5, colour = DRV_COL[drv],
                                    hjust = 0, lineheight = 0.95, margin = margin(b = 3)),
          strip.text = element_blank(), panel.spacing.y = unit(2.2, "mm"),
          panel.background = element_rect(fill = "#F6F7F5", colour = NA))
  if (!nrow(d)) {
    blank <- tibble(biome = factor(CFG$biome_order, levels = CFG$biome_order))
    return(base + facet_wrap(~biome, ncol = 1) +
             geom_text(data = blank, aes(0.5, 0.5, label = "pending"), family = FONT,
                       size = 2.7, colour = INK2, fontface = "italic") +
             coord_cartesian(xlim = c(0, 1), ylim = c(0, 1)))
  }
  base + facet_wrap(~biome, ncol = 1) +
    geom_area(data = d, aes(year, pct_exposed), fill = DRV_COL[drv], alpha = 0.18) +
    geom_line(data = d, aes(year, pct_exposed), colour = DRV_COL[drv], linewidth = 0.7) +
    geom_text(data = ends |> filter(driver == drv), aes(x = y0 + 1, y = ymax * 1.42, label = lab),
              hjust = 0, vjust = 1, family = FONT, size = 2.55, colour = INK) +
    scale_y_continuous(limits = c(0, ymax * 1.5), expand = c(0, 0)) +
    scale_x_continuous(limits = c(y0, y1), expand = c(0, 0))
}
row_lab <- ggplot(tibble(biome = factor(CFG$biome_order, levels = CFG$biome_order))) +
  facet_wrap(~biome, ncol = 1) +
  geom_text(aes(1, 0.5, label = biome), hjust = 1, family = FONT, size = 3.05, colour = INK) +
  coord_cartesian(xlim = c(0, 1), ylim = c(0, 1), clip = "off") +
  labs(title = " \n ") + theme_void_ga() +
  theme(strip.text = element_blank(), panel.spacing.y = unit(2.2, "mm"),
        plot.title = element_text(size = 9.5, lineheight = 0.95, margin = margin(b = 3)))

p_grid <- col_title(paste0("3  Exposure ", y0, "–", y1, ", by biome"),
                    paste0("% of forest exposed (y axis shared within each driver); labels: ", y0, " → ", y1)) /
  wrap_plots(c(list(row_lab), lapply(drivers, cell_plot)), nrow = 1,
             widths = c(0.62, 1, 1, 1, 1)) +
  plot_layout(heights = c(0.13, 1))

# ---- Assemble -------------------------------------------------------------------
title_txt <- paste0("Brazilian forests are increasingly exposed to degradation drivers, ", y0, "–", y1)
foot_txt <- paste0("MapBiomas Collection 11 (30 m, annual). Forest = forest formation, flooded forest, mangrove ",
                   "and wooded restinga of each year. Exposure is not degradation itself: no biomass, ",
                   "structure or biodiversity data are used.")
ga <- (p_ind | p_mid | p_grid) +
  plot_layout(widths = c(0.78, 1, 1.45)) +
  plot_annotation(title = title_txt, caption = foot_txt,
                  theme = theme(plot.title = element_text(family = FONT, face = "bold", size = 17,
                                                          colour = INK, margin = margin(b = 8)),
                                plot.caption = element_text(family = FONT, size = 7.6, colour = INK2,
                                                            hjust = 0, margin = margin(t = 6)),
                                plot.margin = margin(14, 16, 8, 16),
                                plot.background = element_rect(fill = "white", colour = NA)))

save_fig(ga, "graphical_abstract", width = 16, height = 7.2, dpi = 400)
message("13_graphical_abstract: done (isolation ", if (has_isol) "included" else "pending", ").")
