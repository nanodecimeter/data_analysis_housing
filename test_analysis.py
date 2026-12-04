from src.database import create_db_engine
from src.analysis import (
    load_rental_data,
    get_rent_summary,
    get_rent_trend
)


def main():

    engine = create_db_engine()

    try:
        # Retrieve regional dataset
        regional_df = load_rental_data(
            engine,
            "regional_rent_data"
        )

        # Retrieve TLA dataset
        tla_df = load_rental_data(
            engine,
            "tla_rent_data"
        )

        print("\nREGIONAL DATA")
        print(regional_df.head())
        print("Shape:", regional_df.shape)

        print("\nTLA DATA")
        print(tla_df.head())
        print("Shape:", tla_df.shape)

        # 1. Calculate regional rent summary
        regional_summary = get_rent_summary(regional_df)

        print("\nREGIONAL RENT SUMMARY")
        print(regional_summary)

        # 2. Calculate TLA rent summary
        tla_summary = get_rent_summary(tla_df)

        print("\nTLA RENT SUMMARY")
        print(tla_summary)

        # Regional rental trend
        regional_trend = get_rent_trend(
            regional_df,
            location="ALL"
        )

        print("\nREGIONAL RENTAL TREND")
        print(regional_trend.head(10))

        print("\nREGIONAL TREND")
        print("First date:", regional_trend["time_frame"].min())
        print("Last date:", regional_trend["time_frame"].max())
        print("Number of observations:", len(regional_trend))

        # TLA rental trend
        tla_trend = get_rent_trend(
            tla_df,
            location="ALL"
        )

        print("\nTLA RENTAL TREND")
        print(tla_trend.head(10))

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()