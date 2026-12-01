import os
import pandas as pd

def valid_file_extension(file):
    """
    This functions ensure that the correct file extensions is being used

    Args:
        file (str): The file path that we are checking

    Raises:
        ValueError: If we've got the wrong file extensions  (should be .csv)

    Returns:
        True if the file extention is valid
    """

    extention = os.path.splitext(file)[1]
    if not (extention == ".csv"):
        raise ValueError(f"Invalid File {extention} \n File must be a .csv file")
    else:
        return True

def load_csv(file):

    valid_file_extension(file)

    if not os.path.exists(file):
        raise FileNotFoundError(file)

    df = pd.read_csv(
    file,
    keep_default_na=False,
    na_values=[""]
)

    if df.empty:
        raise ValueError("CSV file is empty")

    return df


def load_all_csv(files):

    csv_files = {}

    for file in files:

        if not os.path.exists(file):
            raise FileNotFoundError(file)

        dataset_name = os.path.splitext(
            os.path.basename(file)
        )[0]

        df = load_csv(file)

        csv_files[dataset_name] = df

    return csv_files


# Testing data_ingestion funcionality

# if __name__ == "__main__":

#     files = [
#         "data/raw/detailed-monthly-region-tenancy-november-2026.csv",
#         "data/raw/detailed-monthly-tla-tenancy-november-2026.csv"
#     ]

#     csv_files = load_all_csv(files)

#     for name, df in csv_files.items():

#         print(f"\nLoaded: {name}")
#         print("Shape:", df.shape)
#         print("Columns:", df.columns.tolist())
#         print(df.head())