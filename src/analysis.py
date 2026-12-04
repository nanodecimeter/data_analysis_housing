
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
