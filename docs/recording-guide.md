# Recording guide — target 2 minutes 40 seconds

Use the completed dashboard and README architecture diagram. Keep the final recording between two and three minutes and no longer than three minutes. Narrate in your own voice.

| Time | Show | Explain |
|---|---|---|
| 0:00–0:20 | Dashboard overview | “I built an end-to-end pipeline to compare dog-name popularity across NYC ZIP codes. The unit is a license record, so renewals can appear more than once.” |
| 0:20–0:50 | README architecture | Python retrieves the public API, validates completeness, and loads raw JSON into Snowflake. dbt builds three tested tables. Streamlit reads a verified aggregate export. |
| 0:50–1:15 | dbt models and validation evidence | Explain the staging, local aggregate, and comparison mart. Mention consistent denominators, zero local counts, tests, and the independent raw-data audit. |
| 1:15–2:05 | Dashboard | Select a familiar name, hover over a ZIP on the map, change the minimum sample size, and select a ZIP to compare its top names with citywide reference markers. |
| 2:05–2:30 | One observed result | State a result shown on screen, including its count, local share, citywide share, and difference in percentage points. Use actual dashboard numbers. |
| 2:30–2:40 | Methodology notes | Explain that ZCTAs approximate ZIP geography and that the results describe licensed records rather than the entire dog population. |

Before recording, open the app and README, choose the name and ZIP you want to demonstrate, and confirm the data snapshot has passed validation. Do not show local profiles, private keys, terminal environment variables, or authentication screens.

Before submission, verify that the GitHub repository is accessible to `adashofdata` and `Hibb-bb`, and submit the repository link and your narrated recording through Canvas.
