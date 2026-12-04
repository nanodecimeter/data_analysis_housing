"""Dynamic insight generation. Every sentence is built from computed values;
nothing is hardcoded. Calculations come from src.analysis."""
from dataclasses import dataclass

import pandas as pd

from src.analysis import (build_scope_series, cagr_pct, compute_kpis, get_areas,
                          latest_snapshot, range_change)


@dataclass
class Insight:
    title: str
    body: str
    kind: str = ""        # "", "info" or "warn" (styling only)


def _m(ts) -> str:
    return pd.Timestamp(ts).strftime("%b %Y")


def _names(df, col, fmt, n=3):
    return ", ".join(f"{r.location} ({fmt.format(getattr(r, col))})"
                     for r in df.head(n).itertuples())


def generate_insights(df, scope, start, end, min_bonds) -> list[Insight]:
    out: list[Insight] = []
    pool = get_areas(df)
    if scope:
        pool = pool[pool["location"].isin(scope)]
    snap = latest_snapshot(pool, period=end, min_active_bonds=min_bonds)
    series = build_scope_series(df, scope)
    label = "the selected areas" if scope else "New Zealand"

    # 1. Headline
    k = compute_kpis(series, start, end)
    if k:
        parts = [f"The median weekly rent for {label} was ${k['median_rent']:,.0f} "
                 f"in {_m(k['period'])}."]
        if k["yoy_pct"] is not None:
            parts.append(f"That is {k['yoy_pct']:+.1f}% on a year earlier")
            if k["mom_pct"] is not None:
                parts.append(f"and {k['mom_pct']:+.1f}% on the previous month.")
        out.append(Insight("Where rents stand", " ".join(parts)))

    if snap.empty:
        out.append(Insight("Not enough data", "No areas meet the minimum active-bond "
                           "threshold for this period. Lower the threshold in the sidebar.",
                           "warn"))
        return out

    n = len(snap)
    ranked = snap.dropna(subset=["yoy_pct"]).sort_values("yoy_pct", ascending=False)

    # 2/3. Biggest rises and falls (year on year)
    if not ranked.empty:
        out.append(Insight(
            "Fastest annual rent growth",
            f"Of {n} areas with at least {min_bonds:,} active bonds, the largest "
            f"year-on-year rises in median rent to {_m(end)} were "
            f"{_names(ranked, 'yoy_pct', '{:+.1f}%')}."))
        falling = ranked[ranked["yoy_pct"] < 0].sort_values("yoy_pct")
        if falling.empty:
            low = ranked.iloc[-1]
            out.append(Insight(
                "No annual falls", f"No area recorded a lower median than a year earlier; "
                f"the smallest change was {low['location']} ({low['yoy_pct']:+.1f}%).", "info"))
        else:
            out.append(Insight(
                "Areas with falling rents",
                f"{len(falling)} of {len(ranked)} areas had a lower median than a year earlier, "
                f"led by {_names(falling, 'yoy_pct', '{:+.1f}%')}.", "info"))

    # 4. Change across the selected window
    if pd.Timestamp(start) < pd.Timestamp(end):
        rc = range_change(pool, start, end, min_bonds)
        if len(rc) >= 2:
            top, bot = rc.iloc[0], rc.iloc[-1]
            out.append(Insight(
                f"Change since {_m(start)}",
                f"Between {_m(start)} and {_m(end)}, median rent rose most in "
                f"{top['location']} ({top['change_pct']:+.1f}%, ${top['start_rent']:,.0f} "
                f"to ${top['end_rent']:,.0f}) and least in {bot['location']} "
                f"({bot['change_pct']:+.1f}%)."))

    # 5. Gap between markets
    hi, lo = snap.loc[snap["median_rent"].idxmax()], snap.loc[snap["median_rent"].idxmin()]
    out.append(Insight(
        "Gap between markets",
        f"{hi['location']} has the highest median (${hi['median_rent']:,.0f}/week) and "
        f"{lo['location']} the lowest (${lo['median_rent']:,.0f}), a "
        f"{hi['median_rent'] / lo['median_rent']:.1f}x difference in {_m(end)}."))

    # 6. Long-term growth (nominal)
    s_end = series[series["time_frame"] <= end]
    if not s_end.empty:
        first = s_end.iloc[0]
        last = s_end.iloc[-1]
        bits = []
        for yrs in (5, 10):
            g = cagr_pct(s_end, yrs, end=last["time_frame"])
            if g is not None:
                bits.append(f"{g:.1f}% a year over {yrs} years")
        mult = last["median_rent"] / first["median_rent"]
        out.append(Insight(
            "Long-term trend",
            f"For {label}, the median grew {' and '.join(bits) + ', ' if bits else ''}"
            f"and is {mult:.1f}x its {_m(first['time_frame'])} level of "
            f"${first['median_rent']:,.0f}. Figures are nominal (not adjusted for inflation).",
            "info"))

    # 7. Momentum vs history
    yoy = s_end.dropna(subset=["yoy_pct"])
    if len(yoy) > 60:
        cur = yoy.iloc[-1]
        prior = yoy.iloc[-61:-1]["yoy_pct"].mean()
        peak = yoy.loc[yoy["yoy_pct"].idxmax()]
        rel = "above" if cur["yoy_pct"] > prior else "below"
        out.append(Insight(
            "Momentum",
            f"Annual growth of {cur['yoy_pct']:+.1f}% in {_m(cur['time_frame'])} is {rel} "
            f"the average of {prior:+.1f}% over the preceding 60 months. The highest annual "
            f"growth on record for {label} was {peak['yoy_pct']:+.1f}% in "
            f"{_m(peak['time_frame'])}."))

    # 8. Dispersion
    wide = snap.dropna(subset=["spread_pct"]).sort_values("spread_pct", ascending=False)
    if not wide.empty:
        w = wide.iloc[0]
        out.append(Insight(
            "Widest spread of rents",
            f"{w['location']} has the widest quartile spread: the middle half of rents runs "
            f"${w['lower_quartile_rent']:,.0f}-${w['upper_quartile_rent']:,.0f} against a "
            f"${w['median_rent']:,.0f} median ({w['spread_pct']:.0f}% of the median)."))

    # 9. Concentration
    total = snap["active_bonds"].sum()
    big = snap.loc[snap["active_bonds"].idxmax()]
    if total > 0 and n > 1:
        out.append(Insight(
            "Market size",
            f"{big['location']} holds {big['active_bonds'] / total:.0%} of the "
            f"{total:,} active bonds across the {n} areas shown."))
    return out
