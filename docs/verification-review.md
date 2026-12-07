# Independent verification review

**Verdict: approve the core implementation and revised recording script. No blocking correctness or quality defects were found.**

Reviewed on December 7, 2026 by a separate verifier working read-only. The implementation reviewed is commit `60e00c0`; this follow-up changes documentation and review evidence, not pipeline or dashboard behavior.

## Fresh independent checks

| Check | Result |
|---|---|
| Python tests, including dashboard selectors | 12 passed |
| Original API records and source IDs | 96,459 records; 96,459 unique IDs |
| Eligible comparison population | 92,995 records, 196 ZIP codes, 14,616 names |
| Raw-to-export comparison | All 64,216 observed name/ZIP combinations matched |
| Local and citywide denominators, shares, and percentage-point differences | Zero mismatches |
| Expected complete comparison grid | 2,864,736 rows |
| Original raw-file SHA-256 | Matched the extraction manifest |
| Geographic reference | 221 unique GeoJSON IDs exactly matched the dbt seed |
| Tracked-file credential scan | No credentials detected |
| Script examples and UI sequence | Accurate and consistent with the exported data and dashboard |

The verifier used standard-library `json`, `csv`, and `Counter` to recompute the source data, independently of the project's pandas audit script. The verifier also reran `./scripts/test.sh` and reviewed the SQL models, pipeline code, dashboard, documentation, assignment requirements, and recording script.

## Requirements and quality

The implementation covers API extraction, raw Snowflake storage, three dbt tables, and a Streamlit dashboard with a map, a ZIP comparison chart, a local top-names chart, and interactive selectors. The source is distinct from the class examples. Snapshot data is permitted by the assignment. Airflow is optional extra credit and is not implemented.

The analysis consistently counts license records rather than unique dogs, keeps the citywide benchmark fixed when display filters change, reconstructs zero local counts, and explains the ZCTA approximation and small-sample limitations.

Stored evidence documents 22 passing dbt tests and a successful identical-snapshot reload. The separately observed GitHub Actions run also completed successfully: [Project checks for the implementation commit](https://github.com/EvelynXuNU/nyc-dog-name-warehouse/actions/runs/47812920086).

## Recording script improvement

The previous document was a recording outline. It is now a complete first-person script with six timed narration segments, explicit screen directions, verified examples, and preflight and submission checks.

The narration contains 275 whitespace-delimited written words, or roughly 310 spoken words after reading numbers aloud. Allow 20–30 seconds for transitions and demonstrations. Aim for approximately 2:40–2:55, rehearse with a timer, and ensure the final recording is between two and three minutes.

Every numerical example was checked: Luna's 1.26% citywide share; 10 of 237 records and a 4.22% share in ZIP 11370; the +2.96 percentage-point difference; and Luna's first-place local rank, 24 records, and 1.11% share in ZIP 10025. The script also correctly describes Milo's above-citywide local share.

See [the final script](recording-guide.md) and [its factual checks](recording_validation.json).

## Verification limits and remaining submission work

This independent pass did not rerun a fresh API extraction or live Snowflake queries. It reviewed the prior successful warehouse receipts and checked the original downloaded records against the exported aggregates. It did not assess a finished video, because no recording file is present in this project.

The instructor and TA invitations are still pending acceptance as of this review. Their accounts are `adashofdata` and `Hibb-bb`; invitations have been sent with the owner-approved collaborator access.

Before final submission:

1. Record the narrated 2–3 minute walkthrough and check its actual duration and audio.
2. Confirm that the instructor and TA can access the repository.
3. Submit the repository link and the recording through Canvas.

The script and screenshots support the recording; they do not replace the required video.
