"""Download a checked, immutable Socrata snapshot using source-row keyset paging."""

from __future__ import annotations

import hashlib
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from pipeline.config import ROOT

LOG = logging.getLogger(__name__)
LICENSE_URL = "https://data.cityofnewyork.us/resource/nu7n-tubp.json"
GEO_URL = "https://data.cityofnewyork.us/resource/35j5-n34v.json"
METADATA_URL = "https://data.cityofnewyork.us/api/views/nu7n-tubp.json"


def session() -> requests.Session:
    client = requests.Session()
    client.headers["User-Agent"] = "NYC-Dog-Names-Academic-Project/1.0"
    if token := os.getenv("SOCRATA_APP_TOKEN"):
        client.headers["X-App-Token"] = token
    retry = Retry(
        total=5,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True,
    )
    client.mount("https://", HTTPAdapter(max_retries=retry))
    return client


def get_json(client, url, params=None):
    response = client.get(url, params=params, timeout=(15, 120))
    response.raise_for_status()
    return response.json()


def api_count(client, year):
    result = get_json(
        client,
        LICENSE_URL,
        {"$select": "count(*) AS row_count", "$where": f"extract_year='{int(year)}'"},
    )
    return int(result[0]["row_count"])


def validate_page(rows, seen):
    """Do not silently deduplicate licenses: repeated IDs mean extraction is invalid."""
    for row in rows:
        row_id = row.get("source_row_id")
        if not row_id or row_id in seen:
            raise ValueError(f"Missing or repeated source row identifier: {row_id!r}")
        seen.add(row_id)


def extract(year=2026, page_size=5000) -> Path:
    if not 1 <= page_size <= 50000:
        raise ValueError("page_size must be between 1 and 50000")
    now = datetime.now(timezone.utc)
    batch = now.strftime("%Y%m%dT%H%M%SZ") + "_" + uuid4().hex[:8]
    destination = ROOT / "data" / "raw" / batch
    destination.mkdir(parents=True)
    client = session()
    metadata_before = get_json(client, METADATA_URL)
    expected = api_count(client, year)
    if expected == 0:
        raise ValueError(f"No source records for extract_year={year}")
    seen, last_id = set(), None
    pending = destination / "licenses.jsonl.partial"
    checksum = hashlib.sha256()
    with pending.open("wb") as stream:
        while True:
            where = f"extract_year='{int(year)}'"
            if last_id is not None:
                where += " AND :id > '" + str(last_id).replace("'", "''") + "'"
            fields = ":id AS source_row_id,animalname,animalgender,animalbirth,breedname,zipcode,licenseissueddate,licenseexpireddate,extract_year"
            rows = get_json(
                client,
                LICENSE_URL,
                {"$select": fields, "$where": where, "$order": ":id ASC", "$limit": page_size},
            )
            if not rows:
                break
            validate_page(rows, seen)
            for row in rows:
                if row.get("extract_year") != str(year):
                    raise ValueError("API returned a row from an unexpected extraction year")
                line = (
                    json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
                    + "\n"
                ).encode()
                stream.write(line)
                checksum.update(line)
            last_id = rows[-1]["source_row_id"]
            LOG.info("Extracted %s / %s source records", len(seen), expected)
            if len(rows) < page_size:
                break
    final_count = api_count(client, year)
    metadata_after = get_json(client, METADATA_URL)
    if len(seen) != expected or final_count != expected:
        raise ValueError(
            f"Incomplete or changing source: before={expected}, extracted={len(seen)}, after={final_count}"
        )
    if metadata_before.get("rowsUpdatedAt") != metadata_after.get("rowsUpdatedAt"):
        raise ValueError("Source changed during extraction; retry to obtain a consistent snapshot")
    pending.rename(destination / "licenses.jsonl")
    manifest = {
        "batch_id": batch,
        "extract_year": int(year),
        "retrieved_at": now.isoformat(),
        "source_url": LICENSE_URL,
        "source_rows_updated_at": metadata_after.get("rowsUpdatedAt"),
        "api_count_before": expected,
        "api_count_after": final_count,
        "row_count": len(seen),
        "sha256": checksum.hexdigest(),
        "pagination": "keyset on Socrata :id ASC",
    }
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    LOG.info("Validated snapshot: %s", destination)
    return destination


def geography() -> dict:
    """Publish geometry plus a one-row-per-code dbt seed from the same reference."""
    import csv

    rows = get_json(session(), GEO_URL, {"$limit": 5000, "$order": "zcta5"})
    expected = int(get_json(session(), GEO_URL, {"$select": "count(*) AS n"})[0]["n"])
    if len(rows) != expected or not rows:
        raise ValueError("Incomplete geographic reference")
    codes = [r["zcta5"] for r in rows]
    if len(codes) != len(set(codes)):
        raise ValueError("Geographic reference has duplicate ZCTA codes")
    features = [
        {
            "type": "Feature",
            "id": r["zcta5"],
            "properties": {"zipcode": r["zcta5"]},
            "geometry": r["the_geom"],
        }
        for r in rows
    ]
    folder = ROOT / "data" / "reference"
    folder.mkdir(parents=True, exist_ok=True)
    geo = {"type": "FeatureCollection", "features": features}
    (folder / "nyc_zctas.geojson").write_text(json.dumps(geo, separators=(",", ":")))
    with (ROOT / "dbt" / "seeds" / "nyc_zctas.csv").open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["zipcode"])
        writer.writerows([[c] for c in sorted(codes)])
    manifest = {
        "source_url": GEO_URL,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "row_count": len(codes),
        "definition": "2020 Census ZCTAs clipped to NYC; approximate ZIP geography, not a complete USPS ZIP list",
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest
