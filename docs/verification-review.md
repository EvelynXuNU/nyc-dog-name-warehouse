# Independent verification review

**Verdict: approve the core implementation and revised recording script. No blocking correctness or quality defects were found.**

A separate verifier reviewed the core implementation on December 7, 2026, then reviewed the presentation changes on December 8. The follow-up covers the compact dashboard layout, selected-name highlight, shorter README, and conversational recording script. Data, SQL models, and pipeline logic are unchanged. The 12 Python tests passed again.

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

The revised script uses two loaded tabs and six short sections: a question about Luna's citywide popularity, the README pipeline diagram, the map, the ZIP comparison chart, the local top-names chart, and the conclusion. Each chart has an explicit purpose and finding: the map locates an above-citywide share, the ZIP bars measure the size of that gap, and the local chart distinguishes rank within a ZIP from a name's share compared with the city. Screen directions are separated from the spoken words.

The narration contains 300 whitespace-delimited written words and targets 2:45–3:00 with demonstrations; spoken numbers take additional time, so the actual recording must be rehearsed and timed. The minimum sample size stays at 100 throughout. The separate verifier approved the story, numerical claims, chart explanations, demonstration sequence, and timing, and suggested clarifying the eligible population in the opening; that clarification is included.

The checked examples are Luna's 10 of 237 records in ZIP 11370 (4.22% versus 1.26% citywide, a +2.96 percentage-point gap) and its first-place rank with 24 records in ZIP 10025 (1.11%, below its citywide share). This provides the central finding: a name can rank first within a ZIP while accounting for a smaller share there than across the city. The ending explains that the analysis counts licensing records, including renewals.

See [the revised script](recording-guide.md) and [its factual checks](recording_validation.json). The separate verifier also approved the refreshed chart screenshots.

## Tooltip precision correction

The reported ZIP 11377 hover previously exposed a full-precision difference. Tooltip text is now formatted before being passed to Plotly. The displayed difference is **+0.34 pp**, while the calculation remains **0.340778044041164**. Local and citywide shares display **1.60%** and **1.26%**. The same formatting is used for the ZIP comparison chart. A regression assertion checks the actual Plotly payload, and the corrected tooltip was confirmed in the browser.

## Verification limits and remaining submission work

This independent pass did not rerun a fresh API extraction or live Snowflake queries. It reviewed the prior successful warehouse receipts and checked the original downloaded records against the exported aggregates. It did not assess a finished video, because no recording file is present in this project.

The instructor and TA invitations were pending acceptance when last checked on December 7; confirm their current access before submitting. Their accounts are `adashofdata` and `Hibb-bb`; invitations have been sent with the owner-approved collaborator access.

Before final submission:

1. Record the narrated 2–3 minute walkthrough and check its actual duration and audio.
2. Confirm that the instructor and TA can access the repository.
3. Submit the repository link and the recording through Canvas.

The script and screenshots support the recording; they do not replace the required video.
