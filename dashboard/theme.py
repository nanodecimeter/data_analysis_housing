"""Colour palette, global CSS and Plotly styling."""
import plotly.graph_objects as go

INK = "#0B1F33"
MUTED = "#5B6B7C"
GRID = "#E6EBF1"
PRIMARY = "#1F6FEB"
TEAL = "#0EA5A4"
AMBER = "#F59E0B"
BG_CARD = "#FFFFFF"

# Colour-blind-friendly categorical sequence for multi-area charts
SEQUENCE = ["#1F6FEB", "#F59E0B", "#0EA5A4", "#8B5CF6", "#EF4444",
            "#64748B", "#10B981", "#EC4899", "#0891B2", "#A16207"]
# Sequential scale for rent level (light -> dark blue)
RENT_SCALE = ["#E8F1FD", "#9CC3F7", "#4C8DF0", "#1F6FEB", "#0B3D91"]

CSS = f"""
<style>
.block-container {{ padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1400px; }}
#MainMenu, footer {{ visibility: hidden; }}
h1, h2, h3 {{ color: {INK}; letter-spacing: -0.01em; }}
.page-title {{ font-size: 1.9rem; font-weight: 700; color: {INK}; margin-bottom: 0; }}
.page-sub {{ color: {MUTED}; margin: 0.15rem 0 1.1rem 0; font-size: 0.95rem; }}
.kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
            gap: 14px; margin-bottom: 1.2rem; }}
.kpi {{ background: {BG_CARD}; border: 1px solid {GRID}; border-radius: 14px;
        padding: 16px 18px; box-shadow: 0 1px 2px rgba(11,31,51,.04); }}
.kpi .label {{ font-size: .78rem; text-transform: uppercase; letter-spacing: .05em;
               color: {MUTED}; font-weight: 600; }}
.kpi .value {{ font-size: 1.85rem; font-weight: 700; color: {INK}; margin: 4px 0 2px; }}
.kpi .note {{ font-size: .78rem; color: {MUTED}; }}
.chip {{ display: inline-block; padding: 1px 8px; border-radius: 999px;
         font-size: .78rem; font-weight: 600; margin-right: 6px; }}
.chip.up {{ background: #FEF3C7; color: #92400E; }}
.chip.down {{ background: #CCFBF1; color: #115E59; }}
.chip.flat {{ background: #EEF2F6; color: {MUTED}; }}
.insight {{ background: {BG_CARD}; border: 1px solid {GRID}; border-left: 5px solid {PRIMARY};
            border-radius: 12px; padding: 14px 18px; margin-bottom: 12px; }}
.insight.warn {{ border-left-color: {AMBER}; }}
.insight.info {{ border-left-color: {TEAL}; }}
.insight .t {{ font-weight: 700; color: {INK}; margin-bottom: 2px; }}
.insight .b {{ color: #243447; font-size: .95rem; line-height: 1.5; }}
@media (max-width: 640px) {{ .kpi .value {{ font-size: 1.5rem; }} }}
</style>
"""


def style_fig(fig: go.Figure, title: str | None = None, height: int = 380) -> go.Figure:
    """Apply the shared look to a Plotly figure."""
    fig.update_layout(
        title=dict(text=title, x=0, font=dict(size=16, color=INK)) if title else None,
        height=height,
        margin=dict(l=10, r=10, t=50 if title else 20, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, system-ui, sans-serif", color=INK, size=13),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
        colorway=SEQUENCE,
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig
