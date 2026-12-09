
import pandas as pd
from pathlib import Path

files = [
    "results/docking_results.csv",
    "results/molecular_docking_results.csv",
    "redocking_results.csv"
]

for file in files:
    print("\n------------------------------")
    print("FILE:", file)
    print("------------------------------")

    path = Path(file)

    if not path.exists():
        print("File not found")
        continue

    try:
        df = pd.read_csv(path)

        print("Shape:", df.shape)
        print("Columns:", df.columns.tolist())
        print("\nFirst 5 rows:")
        print(df.head().to_string(index=False))

    except Exception as e:
        print("Error:", e)
