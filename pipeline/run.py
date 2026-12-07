"""CLI entry point: python -m pipeline.run --year 2026."""

from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path

import yaml

from pipeline.config import ANALYTICS_SCHEMA, ROOT, connect, connection_settings, identifier
from pipeline.extract import extract, geography
from pipeline.load import load

LOG = logging.getLogger(__name__)


def build_models():
    """Build with dbt's native authentication; never write secrets to a profile."""
    # dbt State is optional and would introduce a separate cloud account.
    os.environ.setdefault("DBT_RUN_CACHE_DISABLED", "true")
    from dbt.cli.main import dbtRunner

    cfg = connection_settings()
    cfg.pop("login_timeout", None)
    cfg.pop("network_timeout", None)
    cfg.pop("external_browser_timeout", None)
    cfg["schema"] = ANALYTICS_SCHEMA
    cfg["type"] = "snowflake"
    cfg["threads"] = 1
    # Connector and dbt use different names for the same key-pair settings.
    if "private_key_file" in cfg:
        cfg["private_key_path"] = cfg.pop("private_key_file")
    if "private_key_password" in cfg:
        cfg["private_key_passphrase"] = cfg.pop("private_key_password")
    prior = {}
    # Do not persist credentials from environment overrides.
    for key in ["password", "private_key_passphrase", "token"]:
        if key in cfg and not str(cfg[key]).startswith("{{"):
            name = f"DBT_ENV_SECRET_SNOWFLAKE_{key.upper()}"
            prior[name] = os.environ.get(name)
            os.environ[name] = str(cfg[key])
            cfg[key] = "{{ env_var('" + name + "') }}"
    profiles = ROOT / ".local" / "run_profiles"
    profiles.mkdir(parents=True, exist_ok=True)
    (profiles / "profiles.yml").write_text(
        yaml.safe_dump({"nyc_dog_names": {"target": "dev", "outputs": {"dev": cfg}}})
    )
    try:
        result = dbtRunner().invoke(
            ["build", "--project-dir", str(ROOT / "dbt"), "--profiles-dir", str(profiles)]
        )
        if not result.success:
            raise RuntimeError(
                f"dbt build failed; dashboard snapshot was not updated. {result.exception or ''}"
            )
        raw = json.loads((ROOT / "dbt" / "target" / "run_results.json").read_text())
        return [
            {
                "unique_id": r["unique_id"],
                "status": r["status"],
                "failures": r.get("failures"),
                "execution_time": r["execution_time"],
            }
            for r in raw["results"]
        ]
    finally:
        for name, value in prior.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2026)
    parser.add_argument(
        "--snapshot", type=Path, help="Reuse a previously validated raw snapshot directory"
    )
    parser.add_argument("--extract-only", action="store_true")
    parser.add_argument("--refresh-geography", action="store_true")
    parser.add_argument(
        "--build-only",
        action="store_true",
        help="Rebuild the already-loaded raw snapshot; requires --snapshot",
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if args.refresh_geography or not (ROOT / "dbt" / "seeds" / "nyc_zctas.csv").exists():
        geography()
    if args.build_only and not args.snapshot:
        parser.error("--build-only requires --snapshot")
    snapshot = args.snapshot or extract(args.year)
    if args.extract_only:
        print(snapshot)
        return
    from pipeline.export import export

    if args.build_only:
        manifest = json.loads((snapshot / "manifest.json").read_text())
        results = build_models()
        with connect() as connection:
            summary = export(connection, manifest, results)
        LOG.info("SUCCESS: rebuilt and exported %s eligible records", summary["eligible_records"])
        return
    with connect() as connection:
        with connection.cursor() as cur:
            cur.execute(
                f"CREATE SCHEMA IF NOT EXISTS {identifier(connection.database)}.{ANALYTICS_SCHEMA}"
            )
        manifest = load(connection, snapshot)
        results = build_models()
        summary = export(connection, manifest, results)
    LOG.info(
        "SUCCESS: %s raw records, %s eligible records, %s ZIP codes, %s names",
        summary["raw_records"],
        summary["eligible_records"],
        summary["zip_codes"],
        summary["distinct_names"],
    )


if __name__ == "__main__":
    main()
