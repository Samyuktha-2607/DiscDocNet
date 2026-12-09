
import pandas as pd

# Load existing datasets
ml = pd.read_csv("processed/ml_dataset.csv")
compounds = pd.read_csv("processed/compounds.csv")

# Select chemical descriptors
chemical_features = compounds[
    [
        "name",
        "molecular_weight",
        "logp",
        "hbd",
        "hba",
        "tpsa",
        "rotatable_bonds"
    ]
].copy()

# Rename compound name
chemical_features.rename(
    columns={"name": "compound_name"},
    inplace=True
)

# Rename molecular weight to avoid confusion
chemical_features.rename(
    columns={"molecular_weight": "compound_molecular_weight"},
    inplace=True
)

# Remove old compound molecular weight if present
ml.drop(
    columns=["compound_molecular_weight"],
    errors="ignore",
    inplace=True
)

# Merge chemical descriptors
updated = ml.merge(
    chemical_features,
    on="compound_name",
    how="left",
    validate="many_to_one"
)

# Save updated dataset
updated.to_csv(
    "processed/ml_dataset_enhanced.csv",
    index=False
)

print("Chemical features integrated successfully!")
print("Dataset shape:", updated.shape)
print("\nChemical features:")
print(
    updated[
        [
            "compound_name",
            "compound_molecular_weight",
            "logp",
            "hbd",
            "hba",
            "tpsa",
            "rotatable_bonds"
        ]
    ].drop_duplicates().to_string(index=False)
)

print("\nMissing values:", updated.isnull().sum().sum())
