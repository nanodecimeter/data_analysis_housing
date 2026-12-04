# NZ Rental Market Dashboard

Streamlit + Plotly dashboard built on the existing pipeline (`main.py` -> PostgreSQL / `data/processed/`).

## Install

```bash
pip install -r requirements.txt     # adds plotly>=5.24 and streamlit>=1.50
```

## Run (from the project root, next to main.py)

```bash
python main.py                      # only if data/processed/ or the DB is not built yet
streamlit run dashboard/app.py
```

Data source: PostgreSQL tables `regional_rent_data` / `tla_rent_data` if reachable (via `.env`),
otherwise the newest `*region*_cleaned.csv` / `*tla*_cleaned.csv` in `data/processed/`.
Force one with `DASHBOARD_DATA_SOURCE=csv` or `=db`. The active source is shown in the sidebar.

## Test

```bash
python -m pytest tests -q
```

## Project changes

| Path                                               | Change                                                                                                                               |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| `src/analysis.py`                                  | Original 3 functions untouched; analytics appended (YoY/MoM, scope series, KPIs, rankings, range change, CAGR, annual change matrix) |
| `dashboard/app.py`                                 | Entry point, navigation, error handling                                                                                              |
| `dashboard/data_access.py`                         | DB-first loading with CSV fallback; reuses `src` cleaning/validation                                                                 |
| `dashboard/filters.py`                             | Sidebar filters (level, date range, region, area, minimum bonds)                                                                     |
| `dashboard/charts.py`, `theme.py`, `components.py` | Plotly figures, palette/CSS, KPI + insight cards                                                                                     |
| `dashboard/insights.py`                            | Insight text generated from computed values                                                                                          |
| `dashboard/geo.py`                                 | Reference data: TLA -> region mapping, approximate region map positions                                                              |
| `dashboard/views/*.py`                             | One module per page                                                                                                                  |
| `tests/test_dashboard_analysis.py`                 | 13 checks against raw data and the existing backend                                                                                  |
| `requirements.txt`                                 | Added `plotly`, `pytest`; pinned minimum Streamlit                                                                                   |

## Data notes

- `ALL` = national aggregate, `NA` = unallocated bonds; excluded from rankings. Keep `keep_default_na=False` when reading CSVs
  (your `load_csv` does) or "NA" becomes missing.
- Medians cannot be pooled across areas; multi-area rents are active-bond-weighted averages and are labelled.
- Rents are nominal weekly NZ$. No property type/bedroom columns exist, so those filters are not offered.
