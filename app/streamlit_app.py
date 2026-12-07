"""Run with: streamlit run app/streamlit_app.py"""

from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from app.data import load_snapshot, name_comparisons, top_names

st.set_page_config(page_title="Good Names, New York", page_icon="🐾", layout="wide")
st.markdown(
    """<style>
.block-container {max-width:1320px;padding-top:2.5rem;padding-bottom:3rem;}
h1 {font-size:3.4rem!important;letter-spacing:-.06em;line-height:1.05!important;}
h2 {letter-spacing:-.035em;} [data-testid="stMetric"] {background:#fff;border:1px solid #deded5;border-radius:12px;padding:18px;}
[data-testid="stMetricLabel"] {font-size:.85rem;} [data-testid="stMetricValue"] {font-size:1.9rem;}
.eyebrow {font-size:.72rem;letter-spacing:.17em;font-weight:700;color:#0f766e;margin-bottom:.6rem;}
.intro {max-width:760px;font-size:1.08rem;color:#52616a;line-height:1.65;}
</style>""",
    unsafe_allow_html=True,
)


@st.cache_data
def read_data(version):
    return load_snapshot()


pointer = ROOT / "data/processed/current.json"
if not pointer.exists():
    st.title("Good Names, New York")
    st.info(
        "The dashboard is waiting for its first validated warehouse snapshot. Run the pipeline described in the README, then reload."
    )
    st.stop()

counts, summary, quality = read_data(pointer.read_text())
year = summary["extract_year"]
st.markdown(
    f'<div class="eyebrow">NYC DOG NAME OBSERVATORY · {year} EXTRACT</div>', unsafe_allow_html=True
)
st.title("Good names.\nDifferent neighborhoods.")
st.markdown(
    '<p class="intro">Discover the names New York loves, and the ZIP codes that love them a little more. Compare local favorites with the same citywide benchmark.</p>',
    unsafe_allow_html=True,
)
st.caption(
    f"Snowflake-verified snapshot · Retrieved {summary['retrieved_at'][:10]} · License records, including renewals"
)

a, b, c, d = st.columns(4)
a.metric("Eligible license records", f"{summary['eligible_records']:,}")
b.metric("ZIP codes represented", f"{summary['zip_codes']:,}")
c.metric("Distinct usable names", f"{summary['distinct_names']:,}")
d.metric("Records retained", f"{100*summary['eligible_records']/summary['raw_records']:.1f}%")

st.divider()
names = (
    counts[["dog_name", "city_count"]]
    .drop_duplicates()
    .sort_values(["city_count", "dog_name"], ascending=[False, True])
)
controls, narrative = st.columns([1.2, 2.8], gap="large")
with controls:
    name_options = names.dog_name.tolist()
    selected_name = st.selectbox(
        "Explore a name",
        name_options,
        index=name_options.index("LUNA") if "LUNA" in name_options else 0,
        format_func=lambda x: x.title(),
    )
    threshold = st.select_slider(
        "Minimum eligible records per ZIP", options=[0, 25, 50, 100, 250, 500], value=100
    )
    st.caption("This changes which ZIP codes are shown. The citywide denominator stays fixed.")
all_comparisons = name_comparisons(counts, selected_name)
comparisons = all_comparisons.loc[all_comparisons.zip_total >= threshold].copy()
city_share = float(all_comparisons.city_share.iloc[0])
city_count = int(all_comparisons.city_count.iloc[0])
with narrative:
    st.subheader(f"Where does {selected_name.title()} stand out?")
    st.write(
        f"**{city_share:.2%}** of eligible citywide license records use this name (**{city_count:,} records**). Each ZIP is compared with that same reference."
    )
    if not comparisons.empty:
        standout = comparisons.iloc[0]
        direction = "above" if standout.difference_pp >= 0 else "below"
        st.write(
            f"Among the {len(comparisons)} displayed ZIP codes, **{standout.zipcode}** has the largest difference: **{abs(standout.difference_pp):.2f} percentage points {direction}** the benchmark ({standout.local_count:,} of {standout.zip_total:,} records)."
        )

if comparisons.empty:
    st.info(
        "No ZIP codes meet this sample-size threshold. Lower the minimum to explore the available records."
    )
else:
    map_tab, comparison_tab = st.tabs(["Geographic view", "Compare ZIP codes"])
    with map_tab:
        geo = json.loads((ROOT / "data/reference/nyc_zctas.geojson").read_text())
        fig = go.Figure()
        fig.add_trace(
            go.Choropleth(
                geojson=geo,
                featureidkey="id",
                locations=[f["id"] for f in geo["features"]],
                z=[0] * len(geo["features"]),
                colorscale=[[0, "#e7e8e2"], [1, "#e7e8e2"]],
                showscale=False,
                marker_line_color="#ffffff",
                marker_line_width=0.5,
                hoverinfo="skip",
            )
        )
        span = max(0.25, float(comparisons.difference_pp.abs().max()))
        fig.add_trace(
            go.Choropleth(
                geojson=geo,
                featureidkey="id",
                locations=comparisons.zipcode,
                z=comparisons.difference_pp,
                zmin=-span,
                zmax=span,
                colorscale=[[0, "#bf6346"], [0.5, "#f5f1e8"], [1, "#127c75"]],
                marker_line_color="white",
                marker_line_width=0.55,
                colorbar={"title": "Difference<br>(pp)", "thickness": 12, "len": 0.65},
                customdata=comparisons[["local_count", "zip_total", "local_share", "city_share"]],
                hovertemplate="ZIP %{location}<br>%{customdata[0]:,} / %{customdata[1]:,} records<br>Local: %{customdata[2]:.2%}<br>Citywide: %{customdata[3]:.2%}<br>Difference: %{z:+.2f} pp<extra></extra>",
            )
        )
        fig.update_geos(fitbounds="locations", visible=False, projection_type="mercator")
        fig.update_layout(
            height=480,
            margin=dict(l=0, r=0, t=5, b=0),
            paper_bgcolor="#F7F6F2",
            geo_bgcolor="#F7F6F2",
        )
        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False},
            key=f"map_{selected_name}_{threshold}",
        )
        st.caption(
            "Teal = above the benchmark · Rust = below · Gray = no eligible records or below the selected minimum. Areas are NYC-clipped 2020 ZCTAs, an approximation of ZIP codes."
        )
    with comparison_tab:
        if len(comparisons) > 24:
            displayed = pd.concat([comparisons.head(12), comparisons.tail(12)])
            st.caption(
                "Showing the 12 highest and 12 lowest differences. Download the table below for every displayed ZIP."
            )
        else:
            displayed = comparisons
        displayed = displayed.sort_values("difference_pp")
        fig = go.Figure(
            go.Bar(
                x=displayed.difference_pp,
                y=displayed.zipcode,
                orientation="h",
                marker_color=["#127c75" if x >= 0 else "#bf6346" for x in displayed.difference_pp],
                customdata=displayed[["local_count", "zip_total", "local_share", "city_share"]],
                hovertemplate="ZIP %{y}<br>Local: %{customdata[2]:.2%}<br>Citywide: %{customdata[3]:.2%}<br>%{customdata[0]:,} / %{customdata[1]:,} records<br>%{x:+.2f} pp<extra></extra>",
            )
        )
        fig.add_vline(x=0, line_color="#637174", line_width=1)
        fig.update_layout(
            height=600,
            xaxis_title="Difference from citywide share (percentage points)",
            yaxis={"type": "category", "title": None},
            margin=dict(l=0, r=0, t=0, b=0),
            paper_bgcolor="#F7F6F2",
            plot_bgcolor="#F7F6F2",
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

st.divider()
left, right = st.columns([1, 2.4], gap="large")
with left:
    st.subheader("Meet the local favorites")
    options = sorted(comparisons.zipcode.tolist())
    if options:
        preferred = "10025" if "10025" in options else options[0]
        selected_zip = st.selectbox("Choose a ZIP code", options, index=options.index(preferred))
        zip_total = int(comparisons.loc[comparisons.zipcode == selected_zip, "zip_total"].iloc[0])
        st.write(f"**{zip_total:,} eligible license records** in this ZIP.")
        st.caption(
            "Bars show local share. Diamonds show the citywide share on the same scale. Ties are ordered alphabetically."
        )
        selected = all_comparisons.loc[all_comparisons.zipcode == selected_zip].iloc[0]
        st.write(
            f"{selected_name.title()} here: **{selected.local_count:,} records · {selected.local_share:.2%}**"
        )
    else:
        st.info("Lower the minimum to select a ZIP code.")
with right:
    if options:
        top = top_names(counts, selected_zip).iloc[::-1]
        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                name="Local share",
                x=100 * top.local_share,
                y=top.dog_name.str.title(),
                orientation="h",
                marker_color="#127c75",
                customdata=top[["local_count", "zip_total"]],
                hovertemplate="%{y}<br>Local: %{x:.2f}%<br>%{customdata[0]:,} / %{customdata[1]:,} records<extra></extra>",
            )
        )
        fig.add_trace(
            go.Scatter(
                name="Citywide share",
                x=100 * top.city_share,
                y=top.dog_name.str.title(),
                mode="markers",
                marker={
                    "symbol": "diamond",
                    "size": 10,
                    "color": "#bf6346",
                    "line": {"color": "#fff", "width": 1},
                },
                hovertemplate="%{y}<br>Citywide: %{x:.2f}%<extra></extra>",
            )
        )
        fig.update_layout(
            height=420,
            xaxis_title="Share of eligible license records (%)",
            yaxis_title=None,
            margin=dict(l=0, r=10, t=15, b=0),
            legend={"orientation": "h", "y": 1.1, "x": 0},
            paper_bgcolor="#F7F6F2",
            plot_bgcolor="#F7F6F2",
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with st.expander("Explore the numbers"):
    table = comparisons.rename(
        columns={
            "zipcode": "ZIP",
            "local_count": "Name records",
            "zip_total": "Eligible records",
            "local_share": "Local share",
            "city_share": "Citywide share",
            "difference_pp": "Difference (pp)",
        }
    )
    table = table[
        [
            "ZIP",
            "Name records",
            "Eligible records",
            "Local share",
            "Citywide share",
            "Difference (pp)",
        ]
    ]
    display_table = table.copy()
    display_table[["Local share", "Citywide share"]] *= 100
    st.dataframe(
        display_table,
        hide_index=True,
        column_config={
            "Local share": st.column_config.NumberColumn(format="%.2f%%"),
            "Citywide share": st.column_config.NumberColumn(format="%.2f%%"),
            "Difference (pp)": st.column_config.NumberColumn(format="%+.2f"),
        },
        use_container_width=True,
    )
    st.download_button(
        "Download this comparison",
        table.to_csv(index=False),
        file_name=f"{selected_name.lower().replace(' ','_')}_zip_comparison_{year}.csv",
        mime="text/csv",
    )

with st.expander("How to read this analysis"):
    st.markdown(
        """
**The unit is a license record.** Renewals can produce multiple records for one dog. These results describe the published licensing snapshot, not unique dogs or the entire dog population.

**Consistent denominators.** Both local and citywide shares use records with a usable name and a ZIP matching the NYC ZCTA reference. The minimum-size filter changes the display, not the benchmark.

**Percentage points, not percent growth.** A 4% local share versus a 2% citywide share is +2 percentage points. Small groups can have volatile shares; these are descriptive comparisons, not significance tests.

**Conservative cleaning.** Names are trimmed, repeated whitespace is collapsed, and case is standardized. Spellings and punctuation stay distinct. Missing and documented placeholder names are excluded from comparisons. Source records remain in Snowflake.

**Approximate geography.** Census ZCTAs do not cover every valid postal ZIP. An unmatched ZIP is outside this project's reference, not necessarily an invalid address. Extract year is the source's snapshot label, not the license issue year.

**Portable warehouse output.** This app reads an aggregate snapshot exported only after the Snowflake dbt build and tests pass. It does not query live license records. Missing name/ZIP pairs are reconstructed as zero, matching the complete warehouse mart.
"""
    )
    st.dataframe(
        quality.rename(
            columns={"eligibility_reason": "Classification", "record_count": "License records"}
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.caption(
        f"Warehouse model: {summary['warehouse_model']} · Raw input: {summary['raw_records']:,} records · {len([r for r in summary['dbt_results'] if r['unique_id'].startswith('test.')])} dbt tests passed"
    )
    st.markdown(
        "Sources: [NYC dog licensing](https://data.cityofnewyork.us/d/nu7n-tubp) · [NYC ZCTA geography](https://data.cityofnewyork.us/d/35j5-n34v) · [Understanding ZIP geography](https://www.nyc.gov/opendata/news/all-news/ZIP-Code-Boundaries-on-NYC-Open-Data)"
    )
