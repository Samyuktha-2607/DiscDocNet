
import pandas as pd

compounds = pd.read_csv("processed/compound_fingerprints.csv")
protein_features = pd.read_csv("processed/docking_protein_features.csv")
protein_info = pd.read_csv("processed/proteins.csv")
docking = pd.read_csv("results/docking_results.csv")

# Extract UniProt IDs from protein FASTA headers
protein_features["uniprot_id"] = (
    protein_features["protein_id"].str.extract(r"sp\|([^|]+)\|")
)

# Map UniProt IDs to correct gene symbols
protein_mapping = protein_info[
    ["gene_symbol", "uniprot_id"]
].drop_duplicates()

protein_features = protein_features.merge(
    protein_mapping,
    on="uniprot_id",
    how="left"
)

print("Protein mapping:")
print(protein_features[["gene_symbol", "uniprot_id"]])

# Merge compound fingerprints
dataset = docking.merge(
    compounds,
    on="compound_name",
    how="inner"
)

# Merge protein features
dataset = dataset.merge(
    protein_features,
    left_on="target_gene",
    right_on="gene_symbol",
    how="inner"
)

# Keep completed docking records
dataset = dataset[
    (dataset["status"] == "completed") &
    (dataset["binding_energy"].notna())
].copy()

dataset.to_csv("processed/ml_dataset.csv", index=False)

print("\nML dataset created successfully!")
print("Dataset shape:", dataset.shape)

print("\nTarget distribution:")
print(dataset["target_gene"].value_counts().sort_index())

print("\nTotal records:", len(dataset))
