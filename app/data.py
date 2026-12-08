"""Reconstruct zero-count comparisons from the sparse, verified warehouse export."""

from pathlib import Path
import json

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load_snapshot():
    directory = json.loads((ROOT / "data/processed/current.json").read_text())["directory"]
    folder = ROOT / "data/processed" / directory
    # Pointer is a local generated filename, never an arbitrary path.
    if folder.parent != ROOT / "data/processed":
        raise ValueError("Invalid snapshot pointer")
    counts = pd.read_csv(
        folder / "comparisons.csv.gz",
        dtype={"zipcode": str, "dog_name": str},
        keep_default_na=False,
    )
    for col in ["local_share", "city_share", "difference_pp"]:
        counts[col] = counts[col].astype(float)
    for col in ["local_count", "zip_total", "city_count", "city_total", "local_rank"]:
        counts[col] = counts[col].astype(int)
    return (
        counts,
        json.loads((folder / "summary.json").read_text()),
        pd.read_csv(folder / "quality.csv"),
    )


def name_comparisons(counts, name):
    zips = counts[["zipcode", "zip_total"]].drop_duplicates().copy()
    city = counts.loc[counts.dog_name == name]
    if city.empty:
        return pd.DataFrame()
    result = zips.merge(city[["zipcode", "local_count"]], on="zipcode", how="left")
    result["local_count"] = result.local_count.fillna(0).astype(int)
    result["dog_name"] = name
    result["local_share"] = result.local_count / result.zip_total
    result["city_share"] = float(city.city_share.iloc[0])
    result["city_count"] = int(city.city_count.iloc[0])
    result["difference_pp"] = 100 * (result.local_share - result.city_share)
    return result.sort_values(["difference_pp", "zipcode"], ascending=[False, True])


def top_names(counts, zipcode, limit=10):
    return (
        counts.loc[counts.zipcode == zipcode]
        .sort_values(["local_count", "dog_name"], ascending=[False, True])
        .head(limit)
        .copy()
    )


def comparison_hover_data(frame):
    """Format tooltip text before Plotly to avoid signed-format fallbacks."""
    labels = []
    for row in frame.itertuples(index=False):
        difference = round(float(row.difference_pp), 2)
        difference_label = f"{difference:+.2f}" if difference else "0.00"
        labels.append(
            [
                f"{int(row.local_count):,}",
                f"{int(row.zip_total):,}",
                f"{row.local_share:.2%}",
                f"{row.city_share:.2%}",
                difference_label,
            ]
        )
    return labels
