"""Helpers shared by the geography and trends pages."""
import pandas as pd

from src.analysis import get_areas, latest_snapshot

MAX_COMPARE = 10


def comparison_areas(df, f) -> tuple[list[str], bool]:
    """Areas to draw on comparison charts and whether they were auto-picked.
    Uses the user's selection (or the TLAs of the selected regions); if none,
    falls back to the largest areas by active bonds at the end date."""
    snap = latest_snapshot(get_areas(df), period=f.end)
    if snap.empty:
        return [], True
    chosen = f.scope if f.scope else []
    if chosen:
        ranked = snap[snap["location"].isin(chosen)].sort_values("active_bonds", ascending=False)
        return ranked["location"].head(MAX_COMPARE).tolist(), False
    return snap.sort_values("active_bonds", ascending=False)["location"].head(6).tolist(), True


def window_rows(df, locations, f, with_national=False) -> pd.DataFrame:
    keep = list(locations) + (["ALL"] if with_national else [])
    out = df[df["location"].isin(keep)]
    return out[(out["time_frame"] >= f.start) & (out["time_frame"] <= f.end)]
