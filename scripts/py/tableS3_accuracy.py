"""Supplementary Table S3: accuracy of the MapBiomas Collection 11 land-cover maps by biome.

Overall accuracy at legend level 1 and user's/producer's accuracy of the forest formation class
(class 3, legend level 2); the level-2 overall accuracy is also reported, for all years pooled (1985-2024, rows with year == "Total") and for 2024.
Input: MapBiomas Collection 11 accuracy statistics (version 85k_col5_v3), as distributed by MapBiomas.
Usage: python3 scripts/py/tableS3_accuracy.py <repo_root> [outdir]"""
import sys
import pandas as pd

root = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else f"{root}/outputs/col11/tables"
d = pd.read_csv(f"{root}/data/raw/col11/accuracy/mapbiomas_col11_accuracy_by_biome.csv.gz", dtype=str)
BIOME = {"Brasil": "Brazil", "Amazônia": "Amazon", "Mata Atlântica": "Atlantic Forest",
         "Caatinga": "Caatinga", "Cerrado": "Cerrado", "Pampa": "Pampa", "Pantanal": "Pantanal"}

oa = d[(d.level == "l1") & (d.id_class_ref == "Total") & (d.id_class_map == "Total") & (d.year == "Total")]
oa = oa.set_index("territory")["GlobalAccuracy"].astype(float)
oa2 = d[(d.level == "l2") & (d.id_class_ref == "Total") & (d.id_class_map == "Total") & (d.year == "Total")]
oa2 = oa2.set_index("territory")["GlobalAccuracy"].astype(float)  # quoted in the Methods (Brazil, 89.5%)
fc = d[(d.level == "l2") & (d.id_class_ref == "3") & (d.id_class_map == "3")]


def forest(year):
    x = fc[fc.year == year].set_index("territory")
    return x["User_Acc"].astype(float), x["Producer_Acc"].astype(float)


ua_all, pa_all = forest("Total")
ua_24, pa_24 = forest("2024")
rows = []
for k, name in BIOME.items():
    rows.append({"biome": name,
                 "overall_accuracy_l1_1985_2024_pct": round(100 * oa[k], 1),
                 "overall_accuracy_l2_1985_2024_pct": round(100 * oa2[k], 1),
                 "forest_user_acc_1985_2024_pct": round(100 * ua_all[k], 1),
                 "forest_producer_acc_1985_2024_pct": round(100 * pa_all[k], 1),
                 "forest_user_acc_2024_pct": round(100 * ua_24[k], 1),
                 "forest_producer_acc_2024_pct": round(100 * pa_24[k], 1)})
t = pd.DataFrame(rows)
t.to_csv(f"{out}/table_accuracy_col11.csv", index=False)
print(t.to_string(index=False))
