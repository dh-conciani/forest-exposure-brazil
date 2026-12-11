First export of revision_runs.py (3 Dec 2026), run before the fire-decoding fix.
G1 fire classes and all of G2 used the raw fire band (frequency*100 + LULC class), so they
are superseded by the `_v2` export. G1 edge, patch and isolation rows are valid.
Not read by the R pipeline (scripts/11_revision_runs.R reads only data/raw/col11/revision/).
