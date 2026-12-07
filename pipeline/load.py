"""Validate a candidate table before atomically replacing the active raw snapshot."""

import hashlib
import json
import logging
from pathlib import Path
from uuid import uuid4

from pipeline.config import RAW_SCHEMA, identifier

LOG = logging.getLogger(__name__)


def load(connection, snapshot: Path):
    manifest = json.loads((snapshot / "manifest.json").read_text())
    source = (snapshot / "licenses.jsonl").resolve()
    if hashlib.sha256(source.read_bytes()).hexdigest() != manifest["sha256"]:
        raise ValueError("Raw file checksum does not match the validated extraction manifest")
    database = identifier(connection.database)
    schema = f"{database}.{RAW_SCHEMA}"
    candidate = f"{schema}.CANDIDATE_{uuid4().hex.upper()}"
    stage = "LOAD_" + uuid4().hex.upper()
    table = f"{schema}.DOG_LICENSES"
    with connection.cursor() as cur:
        cur.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
        cur.execute(f"SHOW TABLES LIKE 'DOG_LICENSES' IN SCHEMA {schema}")
        if cur.fetchall():
            cur.execute(
                f"SELECT COUNT(*), COUNT(DISTINCT SOURCE_SHA256), MIN(SOURCE_SHA256) FROM {table}"
            )
            count, distinct, sha = cur.fetchone()
            if count == manifest["row_count"] and distinct == 1 and sha == manifest["sha256"]:
                LOG.info("Identical raw snapshot already loaded; reusing %s", table)
                return manifest
        cur.execute(
            f"CREATE TRANSIENT TABLE {candidate} (SOURCE_ROW_ID VARCHAR NOT NULL, EXTRACT_YEAR INTEGER NOT NULL, PAYLOAD VARIANT NOT NULL, BATCH_ID VARCHAR NOT NULL, RETRIEVED_AT TIMESTAMP_TZ NOT NULL, SOURCE_SHA256 VARCHAR NOT NULL)"
        )
        try:
            cur.execute(f"CREATE TEMPORARY STAGE {stage} FILE_FORMAT=(TYPE=JSON)")
            # The file URI is generated locally and never accepts arbitrary SQL.
            uri = ("file://" + str(source)).replace("'", "''")
            cur.execute(f"PUT '{uri}' @{stage} AUTO_COMPRESS=TRUE OVERWRITE=TRUE")
            batch = manifest["batch_id"].replace("'", "''")
            retrieved = manifest["retrieved_at"].replace("'", "''")
            sha = manifest["sha256"]
            cur.execute(
                f"""COPY INTO {candidate}
                FROM (SELECT $1:source_row_id::VARCHAR, $1:extract_year::INTEGER,
                    OBJECT_DELETE($1, 'source_row_id'), '{batch}',
                    TO_TIMESTAMP_TZ('{retrieved}'), '{sha}' FROM @{stage})
                ON_ERROR=ABORT_STATEMENT"""
            )
            cur.execute(
                f"SELECT COUNT(*), COUNT(DISTINCT SOURCE_ROW_ID), COUNT_IF(EXTRACT_YEAR != %s) FROM {candidate}",
                (manifest["extract_year"],),
            )
            count, unique, wrong_year = cur.fetchone()
            if count != manifest["row_count"] or unique != count or wrong_year:
                raise ValueError(
                    f"Candidate validation failed: rows={count}, unique IDs={unique}, wrong year={wrong_year}"
                )
            # CREATE OR REPLACE is atomic: readers see either the prior table or this checked one.
            cur.execute(f"CREATE OR REPLACE TRANSIENT TABLE {table} CLONE {candidate}")
            LOG.info("Promoted %s validated raw rows into %s", count, table)
        finally:
            cur.execute(f"DROP TABLE IF EXISTS {candidate}")
            cur.execute(f"DROP STAGE IF EXISTS {stage}")
    return manifest
