"""Dashboard-wide sidebar filters."""
from dataclasses import dataclass, field

import pandas as pd
import streamlit as st

from dashboard.geo import UNASSIGNED
from src.analysis import get_areas

LEVEL_LABELS = {"Regions": "Region", "Districts & cities (TLA)": "TLA"}


@dataclass
class Filters:
    level: str
    start: pd.Timestamp
    end: pd.Timestamp
    min_active_bonds: int
    regions: list = field(default_factory=list)
    areas: list = field(default_factory=list)
    scope: list = field(default_factory=list)   # locations the KPIs describe ([] = national)

    @property
    def scope_label(self) -> str:
        if not self.scope:
            return "All of New Zealand"
        return self.scope[0] if len(self.scope) == 1 else f"{len(self.scope)} areas"


def _sanitise(key: str, options: list) -> None:
    """Drop stale selections so a changed option list never raises."""
    if key in st.session_state:
        st.session_state[key] = [v for v in st.session_state[key] if v in options]


def render_sidebar(frames: dict[str, pd.DataFrame]) -> tuple[Filters, pd.DataFrame]:
    st.sidebar.markdown("### Filters")
    level_label = st.sidebar.radio("Geography level", list(LEVEL_LABELS), key="level")
    level = LEVEL_LABELS[level_label]
    df = frames[level]
    areas_df = get_areas(df)

    months = sorted(df["time_frame"].unique())
    months = [pd.Timestamp(m) for m in months]
    default_start = max(months[0], months[-1] - pd.DateOffset(years=10))
    default_start = min(m for m in months if m >= default_start)
    start, end = st.sidebar.select_slider(
        "Date range", options=months, value=(default_start, months[-1]),
        format_func=lambda d: d.strftime("%b %Y"), key="date_range")

    regions, areas = [], []
    if level == "Region":
        options = sorted(areas_df["location"].unique())
        _sanitise("areas_Region", options)
        areas = st.sidebar.multiselect("Regions", options, key="areas_Region",
                                       placeholder="All regions")
    else:
        region_options = sorted(r for r in areas_df["region"].unique() if r != UNASSIGNED)
        _sanitise("regions_TLA", region_options)
        regions = st.sidebar.multiselect("Region", region_options, key="regions_TLA",
                                         placeholder="All regions")
        pool = areas_df if not regions else areas_df[areas_df["region"].isin(regions)]
        area_options = sorted(pool["location"].unique())
        _sanitise("areas_TLA", area_options)
        areas = st.sidebar.multiselect("Districts & cities", area_options, key="areas_TLA",
                                       placeholder="All in selected regions")

    min_bonds = st.sidebar.slider(
        "Minimum active bonds for rankings", 0, 1000, 100, step=50,
        help="Medians for areas with few bonds are volatile. Areas below this "
             "threshold are left out of rankings, insights and heatmaps.")

    st.sidebar.caption(
        "Property type and bedroom count are not in the Tenancy Services extracts "
        "used here, so those filters are not offered.")

    scope = list(areas)
    if not scope and regions:
        scope = sorted(areas_df.loc[areas_df["region"].isin(regions), "location"].unique())

    return Filters(level, start, end, min_bonds, regions, areas, scope), df