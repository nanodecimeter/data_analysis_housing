import streamlit as st

from dashboard.components import insight_card, page_header
from dashboard.insights import generate_insights


def render(df, f, source):
    page_header("Statistical insights",
                f"Generated from the current filters · {f.scope_label} · to {f.end:%b %Y}")
    insights = generate_insights(df, f.scope, f.start, f.end, f.min_active_bonds)
    cols = st.columns(2)
    for i, ins in enumerate(insights):
        with cols[i % 2]:
            insight_card(ins.title, ins.body, ins.kind)
    st.caption(f"Rankings only include areas with at least {f.min_active_bonds:,} active bonds. "
               "Rents are nominal. These are descriptive statistics, not explanations of cause.")
