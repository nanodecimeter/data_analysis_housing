from pathlib import Path

from src.data_ingestion import load_all_csv

from src.data_cleaning import (
    standardise_columns,
    clean_data
)

from src.data_validation import validate_columns, validate_data

from src.database import create_db_engine, save_to_database

# Original CSV files
files = [
    "data/raw/detailed-monthly-region-tenancy-november-2026.csv",
    "data/raw/detailed-monthly-tla-tenancy-november-2026.csv"
]


def main():

    
    # 1. Load original CSV files
    datasets = load_all_csv(files)

    # 2. Create PostgreSQL connection
    engine = create_db_engine()

     # 2. Define processed folder
    processed_dir = Path("data/processed")

    # Ensure processed folder exists
    processed_dir.mkdir(parents=True, exist_ok=True)

    # 3. Process each dataset
    for name, df in datasets.items():

        print(f"\nProcessing: {name}")

        # 4. Standardise column names
        df = standardise_columns(df)

        # 5. Check required columns exist
        validate_columns(df)

        # 6. Clean data
        df = clean_data(df)

        # 7. Perform final validation
        validate_data(df)

        # 8. Save cleaned CSV
        output_path = processed_dir / f"{name}_cleaned.csv"

        df.to_csv(output_path, index=False)

        # Save to PostgreSQL
        if "region" in name:
            table_name = "regional_rent_data"
        else:
            table_name = "tla_rent_data"

        save_to_database(df, table_name, engine)

        print(f"Saved: {output_path}")
        print(f"Table: {table_name}")
        print("Shape:", df.shape)

    engine.dispose()



if __name__ == "__main__":
    main()