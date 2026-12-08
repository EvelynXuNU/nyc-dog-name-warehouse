# Good Names, New York

Dog-name popularity across NYC ZIP codes, built with **Python, Snowflake, dbt, and Streamlit**.

**Luna ranks first in ZIP 10025, but its local share is below the citywide average.** It accounts for 24 of 2,156 eligible records there: 1.11%, compared with 1.26% citywide. A name can be a local favorite without being unusually concentrated in that ZIP.

![Dashboard: local and citywide dog-name comparisons](docs/dashboard.png)

## The question

Are New York's most popular dog names also favorites in particular ZIP codes? I compared each name's local share with its citywide share. Raw counts would favor ZIP codes with more licensing records; shares make the comparison more useful.

The 2026 extract contains 96,459 license records. After excluding unusable names and ZIPs outside the geographic reference, the analysis covers **92,995 records across 196 ZIP codes**.

## Design decisions

- **Compare shares, with counts alongside them.** A 4% local share and a 2% citywide share differ by two percentage points. Showing the denominator makes a result based on ten records easier to judge.
- **Keep absent names as zero.** A name with no local records still belongs in the comparison. The final dbt table includes every eligible ZIP/name combination.
- **Use a saved warehouse export for the app.** The dashboard opens without Snowflake credentials and shows the same data throughout a demo. An export is published only after the dbt build and tests pass.
- **Count license records.** Renewals can create multiple records for one dog. I retain those records and describe the results accordingly.

## How it works

```mermaid
flowchart LR
    A[NYC Open Data API] --> B[Python extraction]
    B --> C[Snowflake raw JSON]
    C --> D[dbt: staging]
    D --> E[dbt: local counts]
    E --> F[dbt: comparison table]
    F --> G[Tests and aggregate export]
    G --> H[Streamlit dashboard]
```

The dashboard has a map, a ZIP comparison chart, and a local top-ten chart. Select a name or ZIP to explore the results. Raising the minimum sample size hides smaller ZIP samples while keeping the citywide benchmark fixed.

![Top names in ZIP 10025: bars show local shares and diamonds show citywide shares](docs/dashboard-detail.png)

[More findings and interpretation](docs/findings.md) · [Data models and technical details](docs/technical-reference.md)

## Run locally

Use Python 3.12. The bundled aggregate snapshot is enough to open the dashboard; viewing it does not require a Snowflake account.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
./scripts/run_dashboard.sh
```

To rebuild the warehouse, create a local copy of [the example profile](docs/profiles.example.yml), fill in your existing Snowflake account settings, and run the pipeline:

```bash
mkdir -p .local
cp docs/profiles.example.yml .local/profiles.yml
# Edit .local/profiles.yml with your account settings before running:
./scripts/run_pipeline.sh --year 2026
```

[Setup, authentication, and recovery instructions](docs/technical-reference.md#reproduce) explain the Snowflake permissions and local runtime options. Account settings and raw downloads are excluded from Git.

## Checks

```bash
./scripts/test.sh
```

The project has 22 dbt tests for the warehouse and 12 Python tests, including the dashboard controls. An independent review recomputed all 64,216 observed name/ZIP counts from the original download and matched the exported counts, denominators, and shares.

[Independent review](docs/verification-review.md) · [Warehouse results](docs/validation.json) · [Raw-data audit](docs/independent_validation.json) · [Reload check](docs/reload_validation.json)

## Data and scope

Sources: [NYC Dog Licensing Dataset](https://data.cityofnewyork.us/d/nu7n-tubp) and [NYC-clipped 2020 ZCTAs](https://data.cityofnewyork.us/d/35j5-n34v).

Both local and citywide shares use records with usable names and ZIPs matching that reference. ZCTAs approximate postal ZIP geography and do not cover every valid ZIP. The extract year is the publisher's snapshot label, not the license issue year. These are descriptive results about licensing records; small samples can have volatile shares.

## Project files

| Folder | Contents |
|---|---|
| `pipeline/` | API extraction, Snowflake loading, dbt execution, and export |
| `dbt/` | Three SQL models, geographic seed, and warehouse tests |
| `app/` | Streamlit dashboard and data helpers |
| `tests/` | Python and dashboard checks |
| `docs/` | Findings, technical reference, review evidence, and recording script |

## Final presentation

The [recording script](docs/recording-guide.md) includes a short demo route and conversational narration for a 2–3 minute walkthrough. Record it in your own voice, confirm that `adashofdata` and `Hibb-bb` can access the repository, and submit the repository link and recording through Canvas. Airflow is optional extra credit and is outside this project's scope.
