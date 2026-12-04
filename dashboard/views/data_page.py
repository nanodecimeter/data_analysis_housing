import streamlit as st

from dashboard.components import page_header

NOTES = """
**Source:** NZ Tenancy Services rental bond data (monthly, by region and by territorial authority).

**What the measures mean**
- *Median / quartile / geometric mean rent* are weekly NZ$ rents of bonds active in the month.
- *Active bonds* is the stock of live bonds; *lodged* and *closed* are monthly flows.
- `ALL` is the national aggregate published by Tenancy Services; `NA` is bonds with no allocated location.
  Neither is counted as an area in rankings.

**Limitations**
- Medians and quartiles cannot be pooled exactly across areas. Multi-area rents are active-bond-weighted
  averages of area medians and are labelled as such.
- Rents are nominal, not inflation-adjusted.
- Areas with few bonds have volatile medians, hence the minimum-bond filter.
- Property type and bedroom count are not in these extracts.
- TLA-to-region assignment and map positions are reference data in `dashboard/geo.py`.
"""


def render(df, f, source):
    page_header("Data & methods", f"Loaded from {source}")
    scoped = df[(df["time_frame"] >= f.start) & (df["time_frame"] <= f.end)]
    if f.scope:
        scoped = scoped[scoped["location"].isin(f.scope)]
    st.markdown(NOTES)
    st.markdown(f"#### Filtered data ({len(scoped):,} rows)")
    if scoped.empty:
        st.info("No rows match the current filters.")
        return
    st.dataframe(scoped.sort_values(["time_frame", "location"], ascending=[False, True]),
                 width="stretch", hide_index=True)
    st.download_button("Download filtered CSV", scoped.to_csv(index=False).encode(),
                       "rental_data_filtered.csv", "text/csv")
