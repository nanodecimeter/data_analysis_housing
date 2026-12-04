import pandas as pd
import streamlit as st

from dashboard import charts
from dashboard.components import page_header
from dashboard.views.common import comparison_areas, window_rows
from src.analysis import RENT_METRICS, add_rent_changes, yearly_average


def render(df, f, source):
    page_header("Rental price trends", f"{f.start:%b %Y} – {f.end:%b %Y} · nominal weekly rent, NZ$")

    c1, c2, c3 = st.columns(3)
    metric = c1.selectbox("Measure", list(RENT_METRICS), format_func=RENT_METRICS.get)
    freq = c2.radio("Frequency", ["Monthly", "Yearly"], horizontal=True)
    smooth = c3.checkbox("3-month average", disabled=freq == "Yearly",
                         help="Smooths month-to-month noise in the monthly series.")

    locs, auto = comparison_areas(df, f)
    national = st.checkbox("Include national figure", True)
    if not locs and not national:
        st.info("Nothing to plot.")
        return
    if auto and locs:
        st.caption("Showing the six largest areas. Pick areas in the sidebar to compare your own.")

    keep = locs + (["ALL"] if national else [])
    full = df[df["location"].isin(keep)]
    # compute changes on full history first so the first months in range have a YoY
    full = add_rent_changes(full, metric)
    rows = full[(full["time_frame"] >= f.start) & (full["time_frame"] <= f.end)].copy()
    if rows["time_frame"].nunique() < 2:
        st.warning("Choose a date range of at least two months to see trends.")
        return
    label = RENT_METRICS[metric]

    if freq == "Monthly":
        if smooth:
            rows = rows.sort_values("time_frame")
            rows[metric] = rows.groupby("location")[metric].transform(
                lambda s: s.astype(float).rolling(3, min_periods=3).mean())
        st.plotly_chart(charts.line_chart(rows.dropna(subset=[metric]), metric,
                        f"{label}, monthly", "Weekly rent (NZ$)"), width="stretch")

        kind = st.radio("Change", ["Year-on-year", "Month-on-month"], horizontal=True)
        col = "yoy_pct" if kind == "Year-on-year" else "mom_pct"
        if len(keep) == 1:
            st.plotly_chart(charts.pct_bars(rows, col, f"{kind} change in {label.lower()}"),
                            width="stretch")
        else:
            st.plotly_chart(charts.pct_change_chart(rows, col, f"{kind} change in {label.lower()}"),
                            width="stretch")
        if kind == "Month-on-month":
            st.caption("Month-on-month changes in a median are noisy because the median moves in "
                       "$5-10 steps. Year-on-year is the more reliable comparison.")
    else:
        yearly = yearly_average(rows, metric).rename(columns={"value": "avg"})
        partial = yearly[yearly["n_months"] < 12]
        st.plotly_chart(charts.line_chart(yearly, "avg", f"{label}, calendar-year average",
                        "Weekly rent (NZ$)", markers=True), width="stretch")
        yearly["yoy_pct"] = yearly.sort_values("year").groupby("location")["avg"].pct_change(
            fill_method=None) * 100
        full_years = yearly[yearly["n_months"] == 12]
        if not full_years.empty:
            st.plotly_chart(charts.pct_change_chart(full_years, "yoy_pct",
                            "Year-on-year change in annual average", height=320),
                            width="stretch")
        if not partial.empty:
            st.caption("Years with fewer than 12 months in the selected range are averages of "
                       "the months available: " + ", ".join(
                           f"{int(y)}" for y in sorted(partial["year"].unique())) +
                       ". They are excluded from the % change chart.")
