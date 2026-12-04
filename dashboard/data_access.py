"""Data access: PostgreSQL first (as built by main.py), processed CSVs as fallback.

All cleaning/validation reuses the existing src/ pipeline functions so the
dashboard sees exactly the same types the backend produces.
"""
import os
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import streamlit as st

from src.analysis import add_rent_changes, load_rental_data
from src.data_cleaning import clean_data, standardise_columns
from src.data_ingestion import load_csv
from src.data_validation import validate_columns, validate_data
from dashboard.geo import attach_parent_region

ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = ROOT / "data" / "processed"

LEVELS = {
    "Region": {"table": "regional_rent_data", "csv_glob": "*region*_cleaned.csv"},
    "TLA": {"table": "tla_rent_data", "csv_glob": "*tla*_cleaned.csv"},
}


@dataclass
class Dataset:
    df: pd.DataFrame
    source: str


def _from_database(table: str) -> pd.DataFrame:
    from src.database import create_db_engine  # lazy: .env/psycopg2 only needed here
    engine = create_db_engine()
    try:
        return load_rental_data(engine, table)
    finally:
        engine.dispose()


def _from_csv(pattern: str) -> tuple[pd.DataFrame, str]:
    files = sorted(PROCESSED_DIR.glob(pattern))
    if not files:
        raise FileNotFoundError(
            f"No processed CSV matching '{pattern}' in {PROCESSED_DIR}. Run main.py first.")
    return load_csv(str(files[-1])), files[-1].name


def _prepare(df: pd.DataFrame, level: str) -> pd.DataFrame:
    df = standardise_columns(df)
    validate_columns(df)
    df = clean_data(df)          # idempotent on already-clean data
    validate_data(df)
    df["location"] = df["location"].astype(str)
    df = df.sort_values(["location_id", "time_frame"]).reset_index(drop=True)
    df = add_rent_changes(df)    # mom_pct / yoy_pct for median rent
    return attach_parent_region(df, level)


@st.cache_data(show_spinner="Loading rental data…", ttl=3600)
def load_level(level: str) -> Dataset:
    """Load one geography level. DASHBOARD_DATA_SOURCE = auto | db | csv."""
    mode = os.getenv("DASHBOARD_DATA_SOURCE", "auto").lower()
    spec = LEVELS[level]
    errors = []

    if mode in ("auto", "db"):
        try:
            return Dataset(_prepare(_from_database(spec["table"]), level),
                           f"PostgreSQL table {spec['table']}")
        except Exception as exc:  # connection, missing table, bad env, ...
            errors.append(f"database: {exc}")
            if mode == "db":
                raise RuntimeError("; ".join(errors)) from exc

    raw, name = _from_csv(spec["csv_glob"])
    source = f"processed CSV {name}"
    if errors:
        source += " (database unavailable)"
    return Dataset(_prepare(raw, level), source)
