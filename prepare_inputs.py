"""
prepare_inputs.py
Merges additional crop yields (e.g., CropYield.csv) into the rainfall-yield grid.

Expected input files in the same folder:
  - rainfall_with_chirps_mean_1990_2020_&_crop_yield.csv   (your base)
  - CropYield.csv                                         (new crops by x,y)
Outputs:
  - rainfall_chirps_mean_1990_2020_crop_yield.csv          (merged, safe name)
"""
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).parent
BASE = ROOT / "rainfall_with_chirps_mean_1990_2020_&_crop_yield.csv"
NEW  = ROOT / "CropYield.csv"
OUT  = ROOT / "rainfall_chirps_mean_1990_2020_crop_yield.csv"

if not BASE.exists():
    raise FileNotFoundError(BASE)
if not NEW.exists():
    raise FileNotFoundError(NEW)

base = pd.read_csv(BASE)
new  = pd.read_csv(NEW)

# Drop duplicate/unnamed columns commonly introduced by Excel exports
for c in ["Unnamed: 0", "y.1", "unit"]:
    if c in new.columns:
        new = new.drop(columns=[c])

# Merge on x,y (point grid)
merge_cols = [c for c in ["x","y"] if c in base.columns and c in new.columns]
if len(merge_cols) < 2:
    raise ValueError("Both files must contain x and y columns for merge.")

merged = base.merge(new, on=merge_cols, how="left", suffixes=("", "_new"))

# If any crop columns overlap, fill missing in base from new
for c in new.columns:
    if c in merge_cols:
        continue
    if c in base.columns and f"{c}_new" in merged.columns:
        merged[c] = merged[c].where(~merged[c].isna(), merged[f"{c}_new"])
        merged = merged.drop(columns=[f"{c}_new"])

# Drop any leftover *_new columns
merged = merged[[c for c in merged.columns if not c.endswith("_new")]]

merged.to_csv(OUT, index=False)
print("Wrote:", OUT)
