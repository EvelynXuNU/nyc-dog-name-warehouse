"""Independently reconcile the warehouse export against the original API records."""

from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pandas as pd
from app.data import load_snapshot, name_comparisons


def main():
    counts, summary, quality = load_snapshot()
    raw = pd.read_json(
        ROOT / "data/raw" / summary["batch_id"] / "licenses.jsonl",
        lines=True,
        dtype={"zipcode": "string", "animalname": "string"},
    )
    names = raw.animalname.str.strip().str.replace(r"\s+", " ", regex=True).str.upper()
    zips = raw.zipcode.str.strip().str.replace(r"\.0+$", "", regex=True)
    reference = set(pd.read_csv(ROOT / "dbt/seeds/nyc_zctas.csv", dtype=str).zipcode)
    placeholders = {
        "",
        "UNKNOWN",
        "NAME NOT PROVIDED",
        "NOT PROVIDED",
        "UNNAMED",
        "NO NAME",
        "NONE",
        "N/A",
        "NA",
        "TBD",
    }
    valid_name = names.notna() & ~names.isin(placeholders)
    valid_zip = zips.str.fullmatch(r"[0-9]{5}", na=False)
    eligible = valid_name & valid_zip & zips.isin(reference)
    reasons = pd.Series("eligible", index=raw.index)
    reasons.loc[valid_name & valid_zip & ~zips.isin(reference)] = "outside_zcta_reference"
    reasons.loc[valid_name & ~valid_zip] = "invalid_zip_format"
    reasons.loc[~valid_name] = "missing_or_placeholder_name"
    assert (
        reasons.value_counts().to_dict()
        == quality.set_index("eligibility_reason").record_count.to_dict()
    )
    expected = (
        pd.DataFrame({"zipcode": zips[eligible], "dog_name": names[eligible]})
        .value_counts()
        .rename("expected_count")
        .reset_index()
    )
    joined = expected.merge(counts, on=["zipcode", "dog_name"], how="outer", indicator=True)
    assert joined._merge.eq(
        "both"
    ).all(), "Warehouse and raw data have different name/ZIP combinations"
    assert joined.expected_count.eq(
        joined.local_count
    ).all(), "Warehouse counts differ from the raw data"
    zip_totals = expected.groupby("zipcode").expected_count.sum()
    city_counts = expected.groupby("dog_name").expected_count.sum()
    total = int(eligible.sum())
    assert joined.zip_total.eq(joined.zipcode.map(zip_totals)).all()
    assert joined.city_count.eq(joined.dog_name.map(city_counts)).all()
    expected_difference = 100 * (
        joined.expected_count / joined.zipcode.map(zip_totals)
        - joined.dog_name.map(city_counts) / total
    )
    error = float((expected_difference - joined.difference_pp).abs().max())
    assert error < 1e-8
    luna = name_comparisons(counts, "LUNA")
    assert len(luna) == summary["zip_codes"]
    result = {
        "status": "passed",
        "method": "Independent pandas recomputation from unmodified API JSONL; compared with Snowflake dbt export",
        "raw_rows": len(raw),
        "eligible_rows": total,
        "observed_name_zip_pairs_checked": len(joined),
        "maximum_percentage_point_error": error,
        "quality_classifications_match": True,
        "all_local_counts_match": True,
        "all_denominators_match": True,
        "luna_zip_comparisons": len(luna),
    }
    (ROOT / "docs/independent_validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
