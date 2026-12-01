import pandas as pd
import numpy as np
from src.data_ingestion import load_all_csv

# standardise_columns = ["time_frame","location_id","location","lodged_bonds","active_bonds","closed_bonds","median_rent","geometric_mean_rent","upper_quartile_rent","lower_quartile_rent","log_std_dev_weekly_rent"]

def standardise_columns(df):

    df = df.copy()

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    return df

def convert_data_types(df):

    df = df.copy()

    integer_columns = [
        "location_id",
        "lodged_bonds",
        "active_bonds",
        "closed_bonds",
        "median_rent",
        "geometric_mean_rent",
        "upper_quartile_rent",
        "lower_quartile_rent"
    ]

    # Remove commas from numeric values
    for column in integer_columns:
        df[column] = df[column].astype("string").str.replace(",", "", regex=False)

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        ).astype("Int64")

    # Convert log standard deviation to float
    df["log_std_dev_weekly_rent"] = pd.to_numeric(
        df["log_std_dev_weekly_rent"],
        errors="coerce"
    ).astype(float)

    # Convert reporting period to datetime
    df["time_frame"] = pd.to_datetime(
        df["time_frame"],
        errors="coerce"
    )

    return df


def remove_duplicates(df):
    """
    Remove exact duplicate rows.
    """

    df = df.copy()

    df = df.drop_duplicates()

    return df



def validate_columns(df):

    missing_columns = [
        column for column in standardise_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    return True

def clean_data(df):


    df = convert_data_types(df)

    df = remove_duplicates(df)

    return df



