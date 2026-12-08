# Technical reference

Setup, model definitions, data handling, and validation details for [Good Names, New York](../README.md). Commands assume you are in the repository root.

## Reproduce

Use Python 3.12 and an existing Snowflake account, database, warehouse, and role with permission to create project schemas, tables, and a temporary stage.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
mkdir -p .local
cp docs/profiles.example.yml .local/profiles.yml
```

Edit `.local/profiles.yml` with your existing Snowflake account settings. The default authentication method is Snowflake's local-application OAuth authorization-code flow. The driver opens a browser for account sign-in. Passwords and OAuth tokens are never written into the repository.

```bash
# Extract, validate, load, seed, build three models, run dbt tests, and export.
./scripts/run_pipeline.sh --year 2026

# Start the dashboard using the committed, validated aggregate snapshot.
./scripts/run_dashboard.sh

# Python behavior checks; dbt SQL tests run inside the pipeline.
./scripts/test.sh
```

Open the local URL printed by Streamlit. A warehouse connection is required to rebuild the data, but **not** to view the bundled dashboard snapshot.

For a restricted environment with separate existing Python installations, `.local/runtime.env` can set `DOG_NAMES_PIPELINE_PYTHON` and `DOG_NAMES_APP_PYTHON`. This local machine configuration is ignored by Git. Both default to `.venv/bin/python` in a normal installation.

If macOS file watching is unavailable, start the app with `./scripts/run_dashboard.sh --server.fileWatcherType none`. Authentication is interactive by default; Snowflake may open an account-selection window for a new connection.

### Reuse a validated extraction

```bash
./scripts/run_pipeline.sh --extract-only --year 2026
./scripts/run_pipeline.sh --snapshot data/raw/EXISTING_BATCH_DIRECTORY

# Recover from a failed dbt build after raw loading has already succeeded.
./scripts/run_pipeline.sh --build-only --snapshot data/raw/EXISTING_BATCH_DIRECTORY
```

The snapshot directory must include the extractor's `manifest.json` and `licenses.jsonl`. A SHA-256 check rejects a changed input before warehouse loading. Loading an already-active, identical snapshot reuses the table and does not append duplicate records.

For unattended execution, supply an existing Snowflake key-pair configuration through environment variables; see `.env.example`. The project does not create accounts, private keys, or new account permissions.

## Extraction and loading

The source is the [NYC Dog Licensing Dataset](https://data.cityofnewyork.us/d/nu7n-tubp), published by NYC DOHMH. The [JSON API](https://data.cityofnewyork.us/resource/nu7n-tubp.json) is public; an optional Socrata application token may be provided through `SOCRATA_APP_TOKEN`.

The extractor pages deterministically using Socrata `:id`, preserves one record per source identifier, retries transient errors, and verifies that the selected year's API count matches the extracted count. It also checks that the source's data update timestamp did not change during extraction. These checks are a practical consistency safeguard, not a transactional snapshot guarantee from the API.

Snowflake ingestion uses `PUT` and `COPY INTO` to load JSON into a candidate table with a `VARIANT` payload. Row count, unique identifiers, and extraction year are validated before an atomic `CREATE OR REPLACE ... CLONE` promotes the candidate to the active raw table.

Project objects are isolated in two schemas within the configured database:

- `DOG_NAMES_RAW.DOG_LICENSES`: raw payloads and provenance.
- `DOG_NAMES`: the geographic seed and three dbt tables.

Existing course schemas are not altered. A failed candidate load leaves the active raw table in place; a failed dbt run leaves the last successful dashboard export in place. The three warehouse model replacements themselves are not a single multi-table transaction.

## Data models and definitions

| Model | Grain | Responsibility |
|---|---|---|
| `stg_dog_licenses` | One source license record | Normalize names and ZIP strings, parse dates, retain original values and eligibility reasons |
| `agg_zip_dog_names` | Extraction year × eligible ZIP × observed name | Local counts, ZIP denominators, and local shares |
| `mart_dog_name_comparison` | Extraction year × eligible ZIP × eligible citywide name | Complete grid, citywide shares, percentage-point differences, deterministic local rank |

All three dbt models are materialized as Snowflake **tables**. The final mart includes zero local counts. Its portable export stores nonzero rows and reconstructs zero combinations using the same ZIP denominators and citywide shares, avoiding a large repetitive file.

For a name `n` and ZIP `z`:

```text
local_share(n,z) = eligible license records named n in z / all eligible records in z
city_share(n)    = eligible license records named n / all eligible records citywide
difference_pp   = 100 × (local_share - city_share)
```

A 4% local share and a 2% citywide share produce **+2 percentage points**. Counts and shares are always displayed together.

Percentages and percentage-point differences are displayed to two decimal places. Calculations and the saved aggregate data retain their full precision.

### Cleaning and geography

Names are trimmed, repeated whitespace is collapsed, and case is standardized. Punctuation and spellings remain distinct. The placeholder list is explicit: blank, `UNKNOWN`, `NAME NOT PROVIDED`, `NOT PROVIDED`, `UNNAMED`, `NO NAME`, `NONE`, `N/A`, `NA`, and `TBD`. These labels can occasionally be literal names; this is a documented classification choice, not an assertion about individual dogs.

ZIP codes are kept as five-character text. Records are eligible only when their normalized name is usable and their ZIP exactly matches a code in the [NYC-clipped 2020 ZCTA reference](https://data.cityofnewyork.us/d/35j5-n34v). Both local and citywide denominators use this identical population. Exclusions have mutually exclusive reasons, with name exclusions taking precedence over ZIP exclusions.

[NYC's explanation of ZIP geography](https://www.nyc.gov/opendata/news/all-news/ZIP-Code-Boundaries-on-NYC-Open-Data) distinguishes Census ZCTAs from postal ZIP codes. ZCTAs are approximate geographic areas and do not represent every valid ZIP code. Unmatched ZIPs are outside this project's reference; they are not automatically invalid addresses. Some reference areas are small clipped portions of ZCTAs extending outside NYC.

## Validation

The pipeline checks source and raw-load completeness, identifier uniqueness, and rerun safety. dbt tests check nulls, relationships, accepted classifications, aggregate uniqueness, denominator reconciliation, share ranges and sums, grid completeness, and zero-count arithmetic.

`scripts/verify_snapshot.py` independently recomputes every observed ZIP/name count and all denominators from the original API JSONL using pandas, then compares them with the Snowflake export.

Evidence:

- [Independent verifier review](verification-review.md)
- [Warehouse build summary](validation.json)
- [Independent raw-to-export audit](independent_validation.json)
- [Identical-snapshot reload check](reload_validation.json)
- [Verification SQL](../sql/verify_warehouse.sql)
- [Source geography provenance](../data/reference/manifest.json)
- [Recording script factual checks](recording_validation.json)

## Interpretation and limitations

This is a descriptive analysis of published licensing records. Licensing coverage, renewals, multi-year licenses, missing names, and geographic exclusions affect representation. A higher local share is not evidence of a causal neighborhood effect or statistical significance. Small groups can produce volatile percentages; the default display threshold is 100 eligible records per ZIP.

The source publishes annual extracts. This project uses one snapshot; it does not present historical changes or claim live updates. Airflow is optional extra credit and is outside the implemented core pipeline.

## Repository guide

```text
pipeline/           API extraction, Snowflake load, dbt execution, verified export
dbt/                Three SQL models, geographic seed, model documentation, SQL tests
app/                Streamlit dashboard and reusable data helpers
tests/              Python failure-mode and analytical behavior tests
scripts/            Launchers and independent verification
sql/                Read-only warehouse inspection queries
data/reference/     Published ZCTA geometry and provenance
data/processed/     Versioned aggregate dashboard snapshot
docs/               Validation evidence and recording guide
.local/             Ignored account and runtime configuration
data/raw/           Ignored original API records and extraction manifests
```
