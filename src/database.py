
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL


# Load database credentials from .env
load_dotenv()


def create_db_engine():

    # Get database credentials
    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        database=os.getenv("DB_NAME")
    )

    # Create database engine
    engine = create_engine(connection_url)

    return engine


def save_to_database(df, table_name, engine):

    # Save DataFrame into PostgreSQL
    df.to_sql(
        name=table_name,
        con=engine,
        if_exists="replace",
        index=False
    )

    print(f"Saved {table_name} to PostgreSQL")
