# Walkthrough: from a citywide favorite to local differences

Use two loaded browser tabs: the [README architecture diagram](https://github.com/EvelynXuNU/nyc-dog-name-warehouse#how-it-works) and the dashboard. Read only the blockquotes. The narration is about 300 written words; aim for 2:45–3:00 including clicks, and rehearse with the numbers spoken aloud. Each visualization answers a different question: **where a name stands out, how large the difference is, and which names lead within one ZIP**.

Start with **Luna**, **Minimum eligible records per ZIP = 100**, **Geographic view**, and **Choose a ZIP code = 10025**. Keep the minimum at 100 throughout this recording so all examples remain comparable. Read the printed finding for ZIP 11370; avoid hovering over a different ZIP while explaining that example.

## 1. Start on the README diagram — about 20 seconds

> Luna is the most common name among the eligible records. That made me wonder: is it especially popular everywhere, or do some ZIP codes tell a different story? This dashboard compares local popularity with the citywide pattern.

## 2. Explain how the data gets there — about 30 seconds

*Follow the diagram from the API to Streamlit.*

> Python downloads the 2026 snapshot from NYC Open Data and checks completeness. Snowflake stores the original records. Then three dbt tables clean the names and ZIP codes, calculate local percentages, and add citywide comparisons. Streamlit displays a saved export of those results. I also checked the exported counts against the original download.

## 3. Switch to the dashboard: the map answers “where?” — about 35 seconds

*Keep Luna selected and the minimum at 100. Point to the printed finding above the map.*

> The map answers where Luna stands out. Teal means its local percentage is above the citywide percentage; rust means below. I’ve hidden ZIPs with fewer than a hundred eligible records to reduce small-sample noise.
>
> In ZIP 11370, Luna accounts for 4.22 percent of eligible records, compared with 1.26 percent citywide. This is based on ten Luna records out of 237, so the sample size matters.

## 4. Click “Compare ZIP codes”: this answers “how big is the difference?” — about 25 seconds

> The comparison chart answers how large those differences are. Right of zero means above citywide; left means below. ZIP 11370 is about three percentage points above the benchmark. The map shows location; these bars make the size of the gaps easier to compare.

## 5. Scroll to “Top names in this ZIP”: this answers “which names lead locally?” — about 35 seconds

*Choose ZIP 10025. Point to Luna’s bar and diamond.*

> The last chart asks which names lead within one ZIP. Bars show local percentages; diamonds show citywide percentages.
>
> In ZIP 10025, Luna ranks first with twenty-four records. But its local percentage is 1.11 percent, below 1.26 percent citywide. So even the top-ranked name here is less common, proportionally, than across the city.
>
> That is the distinction these charts reveal: ranking first locally and standing out against the city are two different things.

## 6. Finish — about 15 seconds

*Leave the local comparison chart visible.*

> These results describe license records, including renewals, rather than unique dogs. Together, the charts show where a name stands out, by how much, and how that differs from its local rank.

## What to emphasize

| Visualization | Question | Finding to show | Meaning |
|---|---|---|---|
| Map | Where does Luna stand out? | ZIP 11370 has a 4.22% local share versus 1.26% citywide. | A citywide favorite varies across places. |
| ZIP comparison chart | How large is the difference? | ZIP 11370 is +2.96 percentage points, or about three points, above the benchmark. | The bars make the gaps easier to compare on one scale. |
| Local top-ten chart | Which names lead within a ZIP? | In ZIP 10025, Luna ranks first with 24 records but has a 1.11% share, below 1.26% citywide. | Local rank and an above-citywide share are different measures. |

All citywide percentages use the same eligible population as the local comparisons. The map uses approximate ZIP areas. These figures refer to the committed 2026 extract.

## Before submitting

Rehearse with the actual clicks and scrolling, time the finished video, and keep it between two and three minutes. Check clear audio and a visible dashboard demonstration. Confirm instructor and TA access, then submit the repository link and the actual narrated recording through Canvas. The script and screenshots do not replace the required video.
