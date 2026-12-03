# Extra GEE runs for the revision (Collection 11)

`revision_runs.py` exports the reviewer-driven analyses that the Degradation Module
tables do not cover (details and reviewer comments in `docs/gee_new_runs.md`).

| Run | What | Tasks | Output (Drive `PAPER-DEGRAD-COL11`) |
|---|---|---|---|
| G2 | forest burned **in** year t (fire frequency t > t-1) and total burned area | 39 (1986-2024) | `g2_annual_burned_col11_<year>.csv` |
| G1 | 4 drivers inside forest that is forest in **all** years 1986-2024 | 39 | `g1_stable_forest_col11_<year>.csv` |
| G4 | small patches after dropping patches < 0.5 ha and < 1 ha | 1 | `g4_small_patch_noise_col11.csv` |

G2 uses only the module's `fireFrequency` asset (annual burn = increase of the
cumulative count), so it is consistent with the fire driver of the paper and needs
no separate MapBiomas Fogo asset.

## How to run (Colab)
1. Paste the file in a cell, set `PROJECT`, keep `INSPECT_ONLY = True`, run.
   Check the printed band names (one per year), that edge values look like distances
   in metres (30, 60, ...) and fire values like counts, and that the stable-forest check is > 0.
2. Set `INSPECT_ONLY = False` and run again: 79 tasks start.
   Re-running skips tasks already READY/RUNNING/COMPLETED.
3. Copy the CSVs to `data/raw/col11/revision/` and run
   `DEG_COLLECTION=col11 Rscript run_all.R` (`scripts/11_revision_runs.R`, Tables S13-S15).

Not run here: G3 (projection/pixel size) is answered by the module itself (patch area in
true hectares, GRASS) and by the isolation pipeline in EPSG:5880; G5 needs no export
(accuracy from the ATBD); G7 (edge by neighbouring land use) stays optional; G6 was dropped: R2 8.8 only asks
for the source/year of the "37 % protected" sentence, answered with a citation.
