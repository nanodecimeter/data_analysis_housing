"""Plotly figure builders. No data processing beyond reshaping for display."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from dashboard.geo import REGION_COORDS
from dashboard.theme import AMBER, GRID, PRIMARY, RENT_SCALE, TEAL, style_fig

NZD = "$%{y:,.0f}"


def line_chart(df, y, title, ytitle, hover_fmt=NZD, height=400, markers=False):
    """df: long format with time_frame, location, <y>."""
    fig = px.line(df, x="time_frame", y=y, color="location", markers=markers)
    fig.update_traces(hovertemplate=hover_fmt, line=dict(width=2.2))
    fig.update_yaxes(title=ytitle)
    fig.update_xaxes(title=None)
    return style_fig(fig, title, height)


def band_chart(series, title):
    """Median line with lower-upper quartile band for one scope."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=series["time_frame"], y=series["upper_quartile_rent"],
                             line=dict(width=0), name="Upper quartile",
                             hovertemplate="Upper quartile $%{y:,.0f}"))
    fig.add_trace(go.Scatter(x=series["time_frame"], y=series["lower_quartile_rent"],
                             line=dict(width=0), fill="tonexty",
                             fillcolor="rgba(31,111,235,0.14)", name="Lower quartile",
                             hovertemplate="Lower quartile $%{y:,.0f}"))
    fig.add_trace(go.Scatter(x=series["time_frame"], y=series["median_rent"],
                             line=dict(color=PRIMARY, width=2.6), name="Median",
                             hovertemplate="Median $%{y:,.0f}"))
    fig.update_yaxes(title="Weekly rent (NZ$)")
    return style_fig(fig, title)


def pct_change_chart(df, col, title, height=360):
    """Lines of mom_pct / yoy_pct per location with a zero reference."""
    fig = px.line(df.dropna(subset=[col]), x="time_frame", y=col, color="location")
    fig.update_traces(hovertemplate="%{y:+.1f}%", line=dict(width=1.8))
    fig.add_hline(y=0, line_color="#94A3B8", line_width=1)
    fig.update_yaxes(title="% change", ticksuffix="%")
    fig.update_xaxes(title=None)
    return style_fig(fig, title, height)


def pct_bars(series, col, title, height=330):
    """Single-scope % change as bars (amber = rise, teal = fall)."""
    s = series.dropna(subset=[col])
    colors = np.where(s[col] >= 0, AMBER, TEAL)
    fig = go.Figure(go.Bar(x=s["time_frame"], y=s[col], marker_color=colors,
                           hovertemplate="%{y:+.1f}%"))
    fig.update_yaxes(title="% change", ticksuffix="%")
    return style_fig(fig, title, height)


def rank_bar(df, value_col, label_fmt, title, x_title, top_n=10, ascending=False,
             height=None):
    d = df.dropna(subset=[value_col]).sort_values(value_col, ascending=ascending).head(top_n)
    d = d.iloc[::-1]  # largest at top of horizontal bar
    fig = go.Figure(go.Bar(
        x=d[value_col], y=d["location"], orientation="h",
        marker=dict(color=d[value_col], colorscale=RENT_SCALE),
        text=[label_fmt.format(v) for v in d[value_col]], textposition="outside",
        cliponaxis=False, hovertemplate="%{y}: %{text}<extra></extra>"))
    fig.update_layout(hovermode="closest", xaxis_title=x_title, yaxis_title=None)
    fig.update_xaxes(showgrid=True, gridcolor=GRID)
    return style_fig(fig, title, height or max(280, 34 * len(d) + 90))


def region_map(snapshot, value_col, title):
    """Bubble map at approximate region centroids (size = active bonds)."""
    d = snapshot.copy()
    d["lat"] = d["location"].map(lambda r: REGION_COORDS.get(r, (np.nan, np.nan))[0])
    d["lon"] = d["location"].map(lambda r: REGION_COORDS.get(r, (np.nan, np.nan))[1])
    d = d.dropna(subset=["lat", "lon", value_col])
    if d.empty:
        return None
    d["Median rent"] = d["median_rent"].map("${:,.0f}".format)
    d["Active bonds"] = d["active_bonds"].map("{:,}".format)
    d["YoY"] = d["yoy_pct"].map(lambda v: "n/a" if pd.isna(v) else f"{v:+.1f}%")
    kwargs = dict(
        lat="lat", lon="lon", size="active_bonds", color=value_col,
        color_continuous_scale=RENT_SCALE, size_max=48, zoom=4.3,
        center=dict(lat=-41.0, lon=173.5), hover_name="location",
        hover_data={"Median rent": True, "Active bonds": True, "YoY": True,
                    "lat": False, "lon": False, "active_bonds": False,
                    value_col: False})
    if hasattr(px, "scatter_map"):          # plotly >= 5.24
        fig = px.scatter_map(d, map_style="carto-positron", **kwargs)
    else:
        fig = px.scatter_mapbox(d, mapbox_style="carto-positron", **kwargs)
    fig.update_layout(coloraxis_colorbar=dict(title=None, thickness=12))
    return style_fig(fig, title, 560).update_layout(hovermode="closest",
                                                    margin=dict(l=0, r=0, t=50, b=0))


def treemap(snapshot, title):
    d = snapshot.dropna(subset=["median_rent"])
    if d.empty:
        return None
    fig = px.treemap(d, path=["location"], values="active_bonds", color="median_rent",
                     color_continuous_scale=RENT_SCALE,
                     custom_data=["median_rent", "yoy_pct"])
    fig.update_traces(hovertemplate="<b>%{label}</b><br>Active bonds %{value:,}"
                      "<br>Median $%{customdata[0]:,.0f}<extra></extra>")
    fig.update_layout(coloraxis_colorbar=dict(title="Median $", thickness=12))
    return style_fig(fig, title, 420).update_layout(hovermode="closest")


def change_heatmap(matrix, title, max_years=20):
    m = matrix.iloc[:, -max_years:].astype(float)
    if m.empty:
        return None
    # order rows by latest available year's change so patterns are readable
    m = m.loc[m.iloc[:, -1].sort_values(ascending=False, na_position="last").index]
    zmax = float(np.nanpercentile(np.abs(m.values), 95)) if m.notna().any().any() else 1
    fig = go.Figure(go.Heatmap(
        z=m.values, x=m.columns.astype(str), y=m.index,
        zmin=-zmax, zmax=zmax, zmid=0,
        colorscale=[[0, TEAL], [0.5, "#FFFFFF"], [1, AMBER]],
        colorbar=dict(title="% chg", ticksuffix="%", thickness=12),
        hovertemplate="%{y}<br>%{x}: %{z:+.1f}%<extra></extra>"))
    fig.update_yaxes(autorange="reversed", title=None)
    fig.update_layout(hovermode="closest")
    return style_fig(fig, title, max(320, 26 * len(m) + 110))
