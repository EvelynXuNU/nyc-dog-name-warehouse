"""Prove that reloading the current snapshot neither appends nor replaces it."""

from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline.config import connect, identifier
from pipeline.load import load


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    manifest = json.loads((args.snapshot / "manifest.json").read_text())
    with connect() as connection:
        table = f"{identifier(connection.database)}.DOG_NAMES_RAW.DOG_LICENSES"
        with connection.cursor() as cur:
            cur.execute(
                f"SELECT COUNT(*), MIN(SOURCE_SHA256), COUNT(DISTINCT SOURCE_SHA256), MIN(BATCH_ID) FROM {table}"
            )
            before = cur.fetchone()
        if before[0] != manifest["row_count"] or before[1] != manifest["sha256"] or before[2] != 1:
            raise ValueError("Only the already-active snapshot can be used for the reload check")
        load(connection, args.snapshot)
        with connection.cursor() as cur:
            cur.execute(
                f"SELECT COUNT(*), MIN(SOURCE_SHA256), COUNT(DISTINCT SOURCE_SHA256), MIN(BATCH_ID) FROM {table}"
            )
            after = cur.fetchone()
        if before != after:
            raise ValueError("Reload changed the active snapshot")
    result = {
        "status": "passed",
        "rows_before": before[0],
        "rows_after": after[0],
        "batch_unchanged": True,
        "checksum_unchanged": True,
    }
    (ROOT / "docs/reload_validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
