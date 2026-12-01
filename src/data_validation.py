
import pandas as pd
from pandas.api.types import (
    is_integer_dtype,
    is_float_dtype,
    is_datetime64_any_dtype,
    is_string_dtype
)


# Columns that must exist in our datasets
REQUIRED_COLUMNS = [
    "time_frame",
    "location_id",
    "location",
    "lodged_bonds",
    "active_bonds",
    "closed_bonds",
    "median_rent",
    "geometric_mean_rent",
    "upper_quartile_rent",
    "lower_quartile_rent",
    "log_std_dev_weekly_rent"
]


# Columns that we initially expect not to contain missing values
REQUIRED_NON_NULL_COLUMNS = [
    "time_frame",
    "location_id",
    "location",
    "active_bonds"
]


def validate_columns(df):
    # Check required columns exist
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    return True


def validate_active_bonds(df):
    # Check active bonds aren't negative
    if (df["active_bonds"].dropna() < 0).any():
        raise ValueError("Negative active bond values found")

    return True


def validate_data_types(df):
    # Check columns have expected data types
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

    for column in integer_columns:
        if not is_integer_dtype(df[column]):
            raise TypeError(
                f"{column} must have an integer data type"
            )

    if not is_float_dtype(df["log_std_dev_weekly_rent"]):
        raise TypeError(
            "log_std_dev_weekly_rent must have a float data type"
        )

    if not is_datetime64_any_dtype(df["time_frame"]):
        raise TypeError("time_frame must have a datetime data type")

    if not is_string_dtype(df["location"]):
        raise TypeError("location must have a string data type")

    return True


def validate_missing_values(df):
    # Check for unexpected missing values
    missing_values = df[REQUIRED_NON_NULL_COLUMNS].isnull().sum()

    missing_values = missing_values[missing_values > 0]

    if not missing_values.empty:
        raise ValueError(
            f"Unexpected missing values:\n{missing_values}"
        )

    return True


def validate_data(df):
    validate_columns(df)
    validate_data_types(df)
    validate_active_bonds(df)
    validate_missing_values(df)

    return True
