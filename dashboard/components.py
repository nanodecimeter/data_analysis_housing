"""Small reusable UI pieces (KPI cards, insight cards, notices)."""
import html
import pandas as pd
import streamlit as st


def page_header(title: str, subtitle: str) -> None:
    st.markdown(f'<div class="page-title">{html.escape(title)}</div>'
                f'<div class="page-sub">{html.escape(subtitle)}</div>',
                unsafe_allow_html=True)


def _chip(pct, suffix: str) -> str:
    if pct is None or pd.isna(pct):
        return '<span class="chip flat">n/a</span>'
    cls = "up" if pct > 0.05 else "down" if pct < -0.05 else "flat"
    arrow = "▲" if cls == "up" else "▼" if cls == "down" else "■"
    return f'<span class="chip {cls}">{arrow} {pct:+.1f}%</span>{html.escape(suffix)}'


def kpi_card(label: str, value: str, pct=None, pct_suffix: str = "", note: str = "") -> str:
    delta = f'<div class="note">{_chip(pct, pct_suffix)}</div>' if pct_suffix else ""
    note_html = f'<div class="note">{html.escape(note)}</div>' if note else ""
    return (f'<div class="kpi"><div class="label">{html.escape(label)}</div>'
            f'<div class="value">{html.escape(value)}</div>{delta}{note_html}</div>')


def kpi_row(cards: list[str]) -> None:
    st.markdown(f'<div class="kpi-grid">{"".join(cards)}</div>', unsafe_allow_html=True)


def insight_card(title: str, body: str, kind: str = "") -> None:
    st.markdown(f'<div class="insight {kind}"><div class="t">{html.escape(title)}</div>'
                f'<div class="b">{html.escape(body)}</div></div>', unsafe_allow_html=True)


def fmt_money(x) -> str:
    return "n/a" if x is None or pd.isna(x) else f"${x:,.0f}"
