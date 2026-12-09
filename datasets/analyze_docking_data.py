
import pandas as pd

df = pd.read_csv("results/docking_results.csv")
df2 = pd.read_csv("results/molecular_docking_results.csv")

print("Are both CSV files identical?", df.equals(df2))

print("\nTotal records:", len(df))
print("Duplicate rows:", df.duplicated().sum())

print("\nRecords per compound:")
print(df["compound_name"].value_counts())

print("\nRecords per target:")
print(df["target_gene"].value_counts())

print("\nDocking scores:")
print(
    df.groupby("target_gene")["binding_energy"]
    .agg(["count", "min", "max", "mean"])
)

print("\nDocking status:")
print(df["status"].value_counts(dropna=False))

print("\nAll compound-target pairs:")
print(
    df[["compound_name", "target_gene", "binding_energy", "status"]]
    .to_string(index=False)
)
