import streamlit as st

from dashboard import charts
from dashboard.components import page_header
from dashboard.views.common import comparison_areas, window_rows
from src.analysis import (annual_change_matrix, get_areas, latest_snapshot, range_change)

METRICS = {
    "Median weekly rent": ("median_rent", "${:,.0f}", "Weekly rent (NZ$)"),
    "Year-on-year change": ("yoy_pct", "{:+.1f}%", "% change on a year earlier"),
    "Quartile spread": ("spread_pct", "{:.0f}%", "(upper - lower quartile) / median"),
}


def render(df, regional_df, f, source):
    page_header("Geographic analysis",
                f"How rents differ across New Zealand · snapshot at {f.end:%b %Y}")

    # --- map (always regional: the data has no TLA boundaries/coordinates) ----
    metric_label = st.radio("Colour and rank by", list(METRICS), horizontal=True)
    col, fmt, axis = METRICS[metric_label]

    reg_snap = latest_snapshot(regional_df, period=f.end, min_active_bonds=0)
    area_df = get_areas(df)
    pool = area_df if not f.scope else area_df[area_df["location"].isin(f.scope)]
    snap = latest_snapshot(pool, period=f.end, min_active_bonds=f.min_active_bonds)

    map_col, rank_col = st.columns([3, 2])
    with map_col:
        fig = charts.region_map(reg_snap, col, f"Regions, {f.end:%b %Y}")
        if fig is None:
            st.info("No regional data for this month.")
        else:
            st.plotly_chart(fig, width="stretch")
            st.caption("Bubble size = active bonds. Positions are approximate region "
                       "centres; the dataset contains no boundaries or coordinates.")
    with rank_col:
        if snap.empty:
            st.info("No areas meet the minimum-bond threshold for this selection.")
        else:
            top = st.slider("Areas shown", 5, 25, 10, key="geo_topn")
            order = st.toggle("Lowest first", key="geo_asc")
            st.plotly_chart(charts.rank_bar(
                snap, col, fmt, f"{'Regions' if f.level == 'Region' else 'Districts & cities'}"
                f" by {metric_label.lower()}", axis, top_n=top, ascending=order),
                width="stretch")

    # --- comparison -------------------------------------------------------------
    st.markdown("### Compare areas")
    locs, auto = comparison_areas(df, f)
    if not locs:
        st.info("No areas available for this date.")
        return
    if auto:
        st.caption("Showing the six largest areas. Pick areas in the sidebar to compare your own.")
    elif len(f.scope) > len(locs):
        st.caption(f"Showing the {len(locs)} largest of {len(f.scope)} selected areas.")

    rows = window_rows(df, locs, f, with_national=st.checkbox("Include national median", True))
    if rows["time_frame"].nunique() < 2:
        st.warning("Choose a date range of at least two months to see trends.")
    else:
        index_it = st.toggle("Index to 100 at start of range", help="Makes growth comparable "
                             "between expensive and cheap areas.")
        plot = rows.copy()
        if index_it:
            first = plot.sort_values("time_frame").groupby("location")["median_rent"].transform("first")
            plot["value"] = plot["median_rent"].astype(float) / first.astype(float) * 100
            fig = charts.line_chart(plot, "value", "Median rent, indexed (start = 100)",
                                    "Index", hover_fmt="%{y:.1f}")
        else:
            fig = charts.line_chart(plot, "median_rent", "Median weekly rent", "Weekly rent (NZ$)")
        st.plotly_chart(fig, width="stretch")

    # --- change over window + heatmap ---------------------------------------------
    c1, c2 = st.columns(2)
    with c1:
        rc = range_change(pool, f.start, f.end, f.min_active_bonds)
        if rc.empty:
            st.info("Change-over-range needs two different months with data.")
        else:
            st.plotly_chart(charts.rank_bar(rc, "change_pct", "{:+.1f}%",
                            f"Change in median rent, {f.start:%b %Y} to {f.end:%b %Y}",
                            "% change", top_n=10), width="stretch")
    with c2:
        qualified = snap["location"].tolist()
        matrix = annual_change_matrix(area_df[area_df["location"].isin(qualified)]) \
            if qualified else None
        fig = charts.change_heatmap(matrix, "Annual change in average median rent") \
            if matrix is not None and not matrix.empty else None
        if fig is None:
            st.info("Not enough complete years for a heatmap.")
        else:
            st.plotly_chart(fig, width="stretch")

    with st.expander("Data table"):
        cols = ["location", "region", "active_bonds", "median_rent", "yoy_pct", "mom_pct",
                "lower_quartile_rent", "upper_quartile_rent", "spread_pct"]
        st.dataframe(snap[cols].sort_values("median_rent", ascending=False),
                     width="stretch", hide_index=True)
