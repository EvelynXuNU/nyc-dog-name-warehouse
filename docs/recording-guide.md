# Clear walkthrough script — about 2 minutes 40 seconds

Read the blockquoted narration. The italic directions are actions, not words to read aloud. You only need two loaded tabs: the [README diagram](https://github.com/EvelynXuNU/nyc-dog-name-warehouse#how-it-works) and the dashboard. Rehearse at a comfortable pace and keep the final video between two and three minutes.

Start with **Luna**, **Minimum eligible records per ZIP = 100**, **Geographic view**, and **Choose a ZIP code = 10025**. The figures below refer to the committed 2026 snapshot.

## 1. Start on the README diagram — about 15 seconds

> My project looks at which dog names are popular in different parts of New York City. I wanted to compare how common a name is in one ZIP code with how common it is across the city.

## 2. Explain the pipeline — about 40 seconds

*Stay on the diagram and follow the arrows from the API to the dashboard.*

> The data comes from NYC Open Data. Python downloads it and checks that all the records arrived. I load the original records into Snowflake, then use dbt to create three tables.
>
> The first cleans up names and ZIP codes and marks records we can’t use. The second counts names in each ZIP and calculates their percentages. The third adds the citywide percentage for each name. Streamlit uses these results for the dashboard.

## 3. Switch to the dashboard and show the map — about 40 seconds

*Keep Luna selected. Change the minimum from 100 to 500, then back to 100.*

> Here I’ve selected Luna. Across the records included in this project, 1.26 percent have the name Luna. The map shows where Luna is more or less common than that percentage.
>
> The minimum-sample filter lets me hide ZIP codes with fewer records. I’ll change it from one hundred to five hundred. The citywide percentage stays the same, and I’ll switch it back to one hundred.

## 4. Scroll to “Top names in this ZIP” — about 40 seconds

*Select ZIP 10025. Point to Luna’s bar and diamond.*

> In ZIP 10025, Luna is first with twenty-four records. That is 1.11 percent of this ZIP’s records. The diamond shows the citywide percentage of 1.26 percent.
>
> So Luna is the most popular name within this ZIP, but a slightly smaller percentage of records here are Luna than in the city overall. The bar and diamond let us compare those two percentages.

## 5. Finish with the chart visible — about 25 seconds

> I checked that the dashboard’s numbers match the original data. This is a saved copy of the data, so live updates are not part of this demo.
>
> I’m counting license records because one dog can appear again when its license is renewed. The map uses approximate ZIP areas. The README explains how to run the project.

## What the local comparison means

These are two different comparisons:

- **Rank within ZIP 10025:** Luna has 24 records, more than any other name in that ZIP.
- **Percentage across places:** 24 of 2,156 records in that ZIP are Luna, or 1.11%. Citywide, 1,173 of 92,995 eligible records are Luna, or 1.26%.

Luna can rank first locally while representing a slightly smaller percentage locally than citywide. The bar shows 1.11%; the diamond shows 1.26% on the same scale. You do not need to explain Milo or read the large denominators during the recording.

## Before submitting

Check the actual duration, clear audio, and a visible dashboard demonstration. Confirm that `adashofdata` and `Hibb-bb` can access the repository, then submit the repository link and your narrated video through Canvas. The script and screenshots do not replace the required recording.
