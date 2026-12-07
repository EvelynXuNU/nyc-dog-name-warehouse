"""Export a portable, Snowflake-verified dashboard snapshot after all dbt tests pass."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from uuid import uuid4

import pandas as pd

from pipeline.config import ANALYTICS_SCHEMA, ROOT, identifier


def query_frame(connection, sql):
    with connection.cursor() as cur:
        cur.execute(sql)
        columns = [c[0].lower() for c in cur.description]
        return pd.DataFrame(cur.fetchall(), columns=columns)


def export(connection, manifest, dbt_results):
    schema = f"{identifier(connection.database)}.{ANALYTICS_SCHEMA}"
    counts = query_frame(
        connection,
        f"SELECT * FROM {schema}.MART_DOG_NAME_COMPARISON WHERE LOCAL_COUNT > 0 ORDER BY ZIPCODE, DOG_NAME",
    )
    quality = query_frame(
        connection,
        f"SELECT ELIGIBILITY_REASON, COUNT(*) AS RECORD_COUNT FROM {schema}.STG_DOG_LICENSES GROUP BY 1 ORDER BY 1",
    )
    totals = query_frame(
        connection,
        f"SELECT COUNT(*) AS MART_ROWS, COUNT_IF(LOCAL_COUNT=0) AS ZERO_COUNT_ROWS FROM {schema}.MART_DOG_NAME_COMPARISON",
    ).iloc[0]
    # Independent raw-to-staging check, separate from dbt's aggregate SQL.
    with connection.cursor() as cur:
        cur.execute(
            f"SELECT COUNT(*), COUNT(DISTINCT SOURCE_ROW_ID), COUNT(DISTINCT SOURCE_SHA256), MIN(SOURCE_SHA256) FROM {identifier(connection.database)}.DOG_NAMES_RAW.DOG_LICENSES"
        )
        raw_count, distinct_count, hash_count, source_hash = cur.fetchone()
    eligible = int(quality.loc[quality.eligibility_reason == "eligible", "record_count"].sum())
    if (
        raw_count != distinct_count
        or raw_count != manifest["row_count"]
        or hash_count != 1
        or source_hash != manifest["sha256"]
    ):
        raise ValueError("Warehouse raw counts no longer match extraction")
    if int(counts.local_count.sum()) != eligible or int(quality.record_count.sum()) != raw_count:
        raise ValueError("Dashboard export does not reconcile to warehouse records")
    if counts.empty:
        raise ValueError("No eligible dashboard records")
    parent = ROOT / "data" / "processed"
    parent.mkdir(parents=True, exist_ok=True)
    pending = parent / (".candidate_" + uuid4().hex)
    pending.mkdir()
    counts.to_csv(pending / "comparisons.csv.gz", index=False, compression="gzip")
    quality.to_csv(pending / "quality.csv", index=False)
    summary = {
        **manifest,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "warehouse_model": f"{schema}.MART_DOG_NAME_COMPARISON",
        "raw_records": int(raw_count),
        "eligible_records": eligible,
        "excluded_records": int(raw_count) - eligible,
        "zip_codes": int(counts.zipcode.nunique()),
        "distinct_names": int(counts.dog_name.nunique()),
        "mart_rows": int(totals.mart_rows),
        "zero_count_rows": int(totals.zero_count_rows),
        "export_format": "Nonzero mart rows; absent ZIP/name pairs reconstructed as zero using mart denominators. No raw license records exported.",
        "dbt_results": dbt_results,
    }
    (pending / "summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")
    # Versioned folder + atomic pointer: failed runs never replace the last good dashboard.
    version = parent / manifest["batch_id"]
    if version.exists():
        version = parent / (manifest["batch_id"] + "_" + uuid4().hex[:6])
    pending.rename(version)
    pointer = parent / "current.json.tmp"
    pointer.write_text(json.dumps({"directory": version.name}) + "\n")
    os.replace(pointer, parent / "current.json")
    (ROOT / "docs" / "validation.json").write_text(
        json.dumps(summary, indent=2, default=str) + "\n"
    )
    return summary
