# ============================================================
# temporal_features.py — Reproducible temporal feature generation
# ============================================================
# Usage:
#   python temporal_features.py
# Inputs : Data/data_clean.csv
# Outputs: Data/temporal_features.csv
#
# Formulas:
#   hour_sin = sin(2 * pi * hour / 24)
#   hour_cos = cos(2 * pi * hour / 24)
#   lag_1_<var> = previous observation of the SAME sensor (past only)
#   lag_2_<var> = two observations earlier of the SAME sensor (past only)
#
# Boundary handling:
#   First row of each sensor  -> lag_1 = NaN
#   First two rows of each sensor -> lag_2 = NaN
#   No backfill/ffill (would leak future info); NaNs handled fold-safely
#   by the train-only imputer inside the preprocessing pipeline.

from pathlib import Path
import numpy as np
import pandas as pd

TIME_COL   = "timestamp"
SENSOR_COL = "sensor_node_id"

LAG_SOURCE_COLS = [
    "air_temperature_c",
    "relative_humidity_pct",
    "soil_moisture_pct",
    "soil_temperature_c",
    "solar_radiation_w_m2",
]

def generate_temporal_features(df: pd.DataFrame) -> pd.DataFrame:
    """Generate hour_sin/hour_cos + per-sensor lag_1/lag_2 features."""
    df = df.copy()
    df[TIME_COL] = pd.to_datetime(df[TIME_COL], errors="coerce")
    df = df.sort_values([TIME_COL, "row_id"]).reset_index(drop=True)

    hours = df[TIME_COL].dt.hour.astype(float)
    out = pd.DataFrame({"row_id": df["row_id"].astype(int).values})
    out["hour_of_day"] = hours.astype(int).values
    out["hour_sin"] = np.sin(2 * np.pi * hours / 24.0).values
    out["hour_cos"] = np.cos(2 * np.pi * hours / 24.0).values

    cols = [c for c in LAG_SOURCE_COLS if c in df.columns]
    tmp = df[[SENSOR_COL, TIME_COL, "row_id"] + cols].copy()
    tmp = tmp.sort_values([SENSOR_COL, TIME_COL, "row_id"]).reset_index(drop=True)
    for col in cols:
        g = tmp.groupby(SENSOR_COL, sort=False)[col]
        tmp[f"lag_1_{col}"] = g.shift(1)
        tmp[f"lag_2_{col}"] = g.shift(2)

    lag_cols = [c for c in tmp.columns if c.startswith("lag_1_") or c.startswith("lag_2_")]
    out = out.merge(tmp[["row_id"] + lag_cols], on="row_id", how="left")
    return out.sort_values("row_id").reset_index(drop=True)

if __name__ == "__main__":
    data_dir = Path("Data")
    df_in = pd.read_csv(data_dir / "data_clean.csv")
    df_out = generate_temporal_features(df_in)
    df_out.to_csv(data_dir / "temporal_features.csv", index=False)
    print(f"Saved Data/temporal_features.csv ({len(df_out):,} rows)")
