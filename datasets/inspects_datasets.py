
import pandas as pd
import os

folder = "processed"

for file in os.listdir(folder):

    if file.endswith(".csv"):

        path = os.path.join(folder, file)

        print("\n==============================")
        print("FILE:", file)

        if os.path.getsize(path) == 0:
            print("This CSV file is EMPTY!")
            continue

        try:
            df = pd.read_csv(path)

            print("Shape:", df.shape)
            print("Columns:", df.columns.tolist())

            print("\nFirst 5 rows:")
            print(df.head().to_string())

            print("\nMissing values:")
            print(df.isnull().sum())

        except pd.errors.EmptyDataError:
            print("No readable data found.")
