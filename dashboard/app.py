"""NZ Rental Market Dashboard.  Run from the project root:

    streamlit run dashboard/app.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:          # so `src.` and `dashboard.` import cleanly
    sys.path.insert(0, str(ROOT))

import streamlit as st

from dashboard.data_access import load_level
from dashboard.filters import render_sidebar
from dashboard.theme import CSS
from dashboard.views import data_page, geography, insights_page, overview, trends

st.set_page_config(page_title="NZ Rental Market", page_icon="🏠", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)

PAGES = {
    "Overview": lambda df, reg, f, src: overview.render(df, f, src),
    "Geographic analysis": lambda df, reg, f, src: geography.render(df, reg, f, src),
    "Rental trends": lambda df, reg, f, src: trends.render(df, f, src),
    "Insights": lambda df, reg, f, src: insights_page.render(df, f, src),
    "Data & methods": lambda df, reg, f, src: data_page.render(df, f, src),
}


def main() -> None:
    try:
        datasets = {level: load_level(level) for level in ("Region", "TLA")}
    except Exception as exc:
        st.error("Could not load the rental data.")
        st.code(str(exc))
        st.info("Run `python main.py` to build data/processed/, or check your .env database settings.")
        st.stop()

    frames = {k: v.df for k, v in datasets.items()}
    st.sidebar.markdown("## 🏠 NZ Rental Market")
    page = st.sidebar.radio("Navigate", list(PAGES), label_visibility="collapsed", key="page")
    f, df = render_sidebar(frames)
    st.sidebar.caption(f"Data: {datasets[f.level].source}")

    if f.start > f.end:
        st.warning("Start date is after end date.")
        st.stop()
    PAGES[page](df, frames["Region"], f, datasets[f.level].source)


main()
