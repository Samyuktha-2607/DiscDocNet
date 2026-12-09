
import pandas as pd

df = pd.read_csv("processed/proteins.csv")

ivdd_targets = ["MMP13", "MMP7", "ADAMTS5"]

selected = df[
    df["gene_symbol"].isin(ivdd_targets)
]

print("IVDD-specific proteins:")
print(
    selected[
        ["gene_symbol", "protein_name", "uniprot_id", "pdb_id"]
    ].to_string(index=False)
)

print("\nNumber of proteins:", len(selected))
