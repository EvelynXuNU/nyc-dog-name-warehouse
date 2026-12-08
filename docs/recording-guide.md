# Recording script — about 2 minutes 40 seconds

Use the narration as a starting point and say it in your own words. Read only the blockquotes; italic text describes what to show. Leave time for the clicks and scrolling. Rehearse once with a timer and keep the finished video between two and three minutes.

## Set up

- Open the dashboard and the README architecture diagram in separate tabs. Keep account settings and authentication screens out of the recording.
- Start with **Luna**, **Minimum eligible records per ZIP = 100**, **Geographic view**, and **Choose a ZIP code = 10025**.
- These examples use the committed 2026 snapshot. If the data is refreshed, check the numbers before recording.

## 0:00–0:20 — The question

*Show the dashboard title and the finding about Luna.*

> I wanted to see whether New York's favorite dog names are also favorites in particular ZIP codes. Comparing raw counts would favor larger samples, so I compared each name's local share with its share across the city. The project is called Good Names, New York.

## 0:20–0:50 — The pipeline

*Switch to the README architecture diagram.*

> Python downloads the data from NYC Open Data and checks that the download is complete. I load the original JSON into Snowflake, then use dbt to build three tables: staging records, local name counts, and a comparison table. The Streamlit app reads a saved aggregate export, so the demo uses a consistent snapshot and opens without a database login.

## 0:50–1:25 — The finding

*Return to the dashboard and scroll to “Top names in this ZIP.” Keep ZIP 10025 selected. Point to Luna's bar and the citywide diamond, then Milo's.*

> Here's the result I found interesting. In ZIP 10025, Luna ranks first, with twenty-four records. But its local share is 1.11 percent, slightly below the 1.26 percent citywide share. Milo's local share is above its citywide share. The bars and diamonds make that distinction visible: being a local favorite doesn't necessarily mean a name is unusually common there.

## 1:25–2:00 — The map and sample size

*Scroll back to the map. Show the printed comparison for ZIP 11370. Move the minimum from 100 to 500, then return it to 100.*

> The map shows where Luna is above or below that citywide share. In ZIP 11370, ten of 237 records are Luna: 4.22 percent, or 2.96 percentage points above the benchmark. That's only ten records, so sample size matters. Raising the minimum hides smaller samples, while the citywide comparison stays fixed.

## 2:00–2:25 — Two choices and the checks

*Open “Data & methodology,” or briefly show the dbt model files in the repository.*

> One choice was to count license records, because renewals prevent treating every record as a different dog. I also kept zero counts for names absent from a ZIP. I checked the warehouse with dbt tests and matched every observed name-and-ZIP count back to the original download.

## 2:25–2:40 — Close

*Leave the map visible or return to the README.*

> The geographic areas approximate postal ZIP codes, and these results describe licensing records. The repository includes the pipeline, tests, and instructions to reproduce the dashboard.

## Before submitting

- Check that your recording includes the pipeline and a live dashboard demonstration, has clear audio, and lasts 2–3 minutes without exceeding 3 minutes.
- Confirm that the instructor and TA can access the private repository. Their invitations require acceptance.
- Submit the repository link and narrated video through Canvas. The script and screenshots do not replace the required recording.
