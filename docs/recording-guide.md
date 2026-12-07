# Recording script — target 2 minutes 40 seconds

Read only the blockquoted narration. Italic text gives screen directions. The narration is about 275 written words, or roughly 310 when numbers are read aloud. At about 130–135 words per minute, allow 20–30 seconds for screen transitions and demonstrations; aim for approximately 2:40–2:55. Rehearse once with a timer and keep the finished recording between 2 and 3 minutes.

## Prepare before recording

- Open the dashboard, the GitHub README architecture diagram, and `docs/validation.json` in separate tabs. Avoid account settings, local profiles, private keys, and authentication windows.
- In the dashboard, select **Luna**, set **Minimum eligible records per ZIP = 100**, select **Geographic view**, and leave **Choose a ZIP code = 10025**.
- The figures below refer to the committed 2026 snapshot. If you refresh the pipeline, verify the numbers before using this script.
- Speak in your own voice. The recording should explain your work as you would to an interviewer.

## 0:00–0:20 — Introduce the question

*Show the dashboard title and summary cards.*

> This is Good Names, New York, an end-to-end data pipeline exploring which dog names are especially popular in different NYC ZIP codes. The dataset contains license records, including renewals, so I’m comparing records rather than unique dogs.

## 0:20–0:50 — Explain the pipeline

*Show the architecture diagram in the README.*

> Python downloads the 2026 extract from NYC Open Data in ordered pages. It checks the API row count and source update timestamp, then loads the original JSON into a Snowflake candidate table. Only a validated load becomes the active raw snapshot. dbt then builds three tables: cleaned staging records, local name counts, and the final comparison table.

## 0:50–1:15 — Explain the analytical and quality checks

*Briefly show `docs/validation.json`, then return to the dashboard.*

> Both local and citywide shares use the same eligible population: usable names and ZIP codes matching the geographic reference. Names absent from a ZIP receive a zero count. All twenty-two dbt tests and twelve Python tests passed. A separate audit also matched every observed name-and-ZIP count to the original API records.

## 1:15–1:55 — Demonstrate the map and filter

*Keep Luna selected. Show the map and the sentence identifying ZIP 11370. Hover over that area if convenient; the printed comparison above the map already shows its count and difference. Move the minimum from 100 to 500, then return it to 100.*

> Luna represents 1.26 percent of eligible citywide records. With the minimum set to one hundred, ZIP 11370 has ten Luna records out of 237: 4.22 percent locally. That is 2.96 percentage points above the citywide share. Raising the minimum hides smaller samples, but the citywide benchmark stays fixed.

## 1:55–2:25 — Demonstrate the local top names

*Scroll to “Meet the local favorites.” Keep or reselect ZIP 10025. Point to the bars and diamond markers.*

> In ZIP 10025, bars show local shares and diamonds show citywide shares. Luna ranks first locally, with twenty-four records, but its 1.11 percent share is slightly below the citywide benchmark. Milo’s local share is above its citywide share. Being locally popular and being unusually concentrated are different questions.

## 2:25–2:40 — Close with the limitations

*Show “How to read this analysis,” or leave the local comparison chart visible.*

> The app reads a verified aggregate snapshot exported from Snowflake. ZCTAs approximate postal ZIP geography, and small samples can be volatile. These comparisons describe licensing records; they are not population estimates or significance tests.

## Final checks before submitting

- Ensure the final video contains both a pipeline explanation and an actual dashboard demonstration, lasts 2–3 minutes, and does not exceed 3 minutes.
- The instructor and TA must accept their repository invitations, or otherwise have access, before grading. Verify access for `adashofdata` and `Hibb-bb`.
- Submit the GitHub repository link and your narrated recording through Canvas. A script or screenshots do not replace the required video.
