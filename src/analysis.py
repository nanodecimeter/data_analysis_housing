
import pandas as pd


# 1. Load data from PostgreSQL
def load_rental_data(engine, table_name):

    df = pd.read_sql_table(
        table_name,
        con=engine
    )

    return df


# 2. Calculate descriptive statistics
def get_rent_summary(df):

    rent_columns = [
        "median_rent",
        "geometric_mean_rent",
        "upper_quartile_rent",
        "lower_quartile_rent"
    ]

    summary = df[rent_columns].describe()

    return summary


# 3. Extract rental trends over time
def get_rent_trend(df, location="ALL"):

    trend = df[df["location"] == location].copy()

    trend = trend[
        ["time_frame", "median_rent"]
    ]

    trend = trend.sort_values("time_frame")

    trend = trend.reset_index(drop=True)

    return trend

NATIONAL = "ALL"
NON_AREA_LOCATIONS = ["ALL", "NA"]
RENT_METRICS = {
    "median_rent": "Median rent",
    "geometric_mean_rent": "Geometric mean rent",
    "upper_quartile_rent": "Upper quartile rent",
    "lower_quartile_rent": "Lower quartile rent",
}


def get_areas(df):
    """Rows for real areas only (drops the ALL aggregate and unallocated NA)."""
    return df[~df["location"].isin(NON_AREA_LOCATIONS)].copy()


def add_rent_changes(df, value_col="median_rent", key="location_id"):
    
    df = df.copy()
    values = df[[key, "time_frame", value_col]].copy()
    values[value_col] = values[value_col].astype(float)

    for label, months in (("mom_pct", 1), ("yoy_pct", 12)):
        prior = values.copy()
        prior["time_frame"] = prior["time_frame"] + pd.DateOffset(months=months)
        prior = prior.rename(columns={value_col: "_prior"})
        df = df.merge(prior, on=[key, "time_frame"], how="left")
        df[label] = (df[value_col].astype(float) / df["_prior"] - 1) * 100
        df = df.drop(columns="_prior")

    return df


def build_scope_series(df, locations=None):
   
    columns = ["time_frame", "location_id", "location", "active_bonds",
               "lodged_bonds", "closed_bonds", "median_rent",
               "geometric_mean_rent", "upper_quartile_rent",
               "lower_quartile_rent", "n_areas"]
    sub = df[df["location"] == NATIONAL] if not locations \
        else df[df["location"].isin(locations)]
    if sub.empty:
        return pd.DataFrame(columns=columns + ["mom_pct", "yoy_pct"])

    sub = sub.copy()
    weight = sub["active_bonds"].astype(float)
    rent_cols = ["median_rent", "geometric_mean_rent",
                 "upper_quartile_rent", "lower_quartile_rent"]
    for col in rent_cols:
        sub[f"_w_{col}"] = sub[col].astype(float) * weight

    agg = {c: (c, "sum") for c in ["active_bonds", "lodged_bonds", "closed_bonds"]}
    agg.update({f"_w_{c}": (f"_w_{c}", "sum") for c in rent_cols})
    agg["n_areas"] = ("location", "nunique")
    out = sub.groupby("time_frame").agg(**agg).reset_index()

    for col in rent_cols:
        out[col] = out[f"_w_{col}"] / out["active_bonds"].astype(float)
        out = out.drop(columns=f"_w_{col}")

    out["location_id"] = 0
    out["location"] = (locations[0] if locations and len(locations) == 1
                       else "All of NZ" if not locations
                       else f"{len(locations)} selected areas")
    out = out.sort_values("time_frame").reset_index(drop=True)
    return add_rent_changes(out)[columns + ["mom_pct", "yoy_pct"]]


def compute_kpis(series, start, end):

    window = series[(series["time_frame"] >= start) & (series["time_frame"] <= end)]
    if window.empty:
        return None
    last = window.iloc[-1]
    return {
        "period": last["time_frame"],
        "active_bonds": int(last["active_bonds"]),
        "lodged_in_range": int(window["lodged_bonds"].sum()),
        "months_in_range": int(len(window)),
        "median_rent": float(last["median_rent"]),
        "geometric_mean_rent": float(last["geometric_mean_rent"]),
        "yoy_pct": None if pd.isna(last["yoy_pct"]) else float(last["yoy_pct"]),
        "mom_pct": None if pd.isna(last["mom_pct"]) else float(last["mom_pct"]),
    }


def latest_snapshot(df, period=None, min_active_bonds=0):

    areas = get_areas(df)
    if areas.empty:
        return areas
    period = period if period is not None else areas["time_frame"].max()
    snap = areas[areas["time_frame"] == period].copy()
    snap = snap[snap["active_bonds"] >= min_active_bonds]
    snap["spread_pct"] = (
        (snap["upper_quartile_rent"].astype(float)
         - snap["lower_quartile_rent"].astype(float))
        / snap["median_rent"].astype(float) * 100
    )
    return snap.reset_index(drop=True)


def range_change(df, start, end, min_active_bonds=0):

    areas = get_areas(df)
    ends = areas[areas["time_frame"].isin([start, end])]
    wide = ends.pivot_table(index="location", columns="time_frame",
                            values="median_rent", aggfunc="first")
    if start not in wide.columns or end not in wide.columns or start == end:
        return pd.DataFrame(columns=["location", "start_rent", "end_rent", "change_pct"])
    wide = wide.dropna(subset=[start, end])
    bonds = areas[areas["time_frame"] == end].set_index("location")["active_bonds"]
    wide = wide[bonds.reindex(wide.index).fillna(0) >= min_active_bonds]
    out = pd.DataFrame({
        "location": wide.index,
        "start_rent": wide[start].astype(float).values,
        "end_rent": wide[end].astype(float).values,
    })
    out["change_pct"] = (out["end_rent"] / out["start_rent"] - 1) * 100
    return out.sort_values("change_pct", ascending=False).reset_index(drop=True)


def cagr_pct(series, years, end=None):

    s = series.set_index("time_frame")["median_rent"].astype(float)
    if s.empty:
        return None
    end = end if end is not None else s.index.max()
    begin = end - pd.DateOffset(years=years)
    if end not in s.index or begin not in s.index:
        return None
    return ((s[end] / s[begin]) ** (1 / years) - 1) * 100


def yearly_average(df, value_col="median_rent"):
    
    tmp = df.copy()
    tmp[value_col] = tmp[value_col].astype(float)   # nullable Int64 -> plain float
    tmp["year"] = tmp["time_frame"].dt.year
    out = (tmp.groupby(["location", "year"])
              .agg(value=(value_col, "mean"), n_months=("time_frame", "nunique"))
              .reset_index())
    out["time_frame"] = pd.to_datetime(out["year"].astype(str) + "-01-01")
    return out


def annual_change_matrix(df, value_col="median_rent"):

    yearly = yearly_average(df, value_col)
    yearly = yearly[yearly["n_months"] == 12]
    if yearly.empty:
        return pd.DataFrame()
    wide = yearly.pivot(index="location", columns="year", values="value")
    wide = wide.reindex(columns=range(int(wide.columns.min()), int(wide.columns.max()) + 1))
    return wide.pct_change(axis=1, fill_method=None) * 100

