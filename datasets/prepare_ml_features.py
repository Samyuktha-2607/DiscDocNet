
import pandas as pd

# Load integrated dataset
df = pd.read_csv("processed/ml_dataset.csv")

# Select input features
categorical_features = [
    "compound_name",
    "target_gene"
]

protein_features = [
    "sequence_length",
    "molecular_weight",
    "isoelectric_point"
]

amino_acid_features = [
    col for col in df.columns if col.startswith("AA_")
]

# Combine selected features
X = df[
    categorical_features +
    protein_features +
    amino_acid_features
].copy()

# Convert compound and target names into numerical columns
X = pd.get_dummies(
    X,
    columns=categorical_features,
    dtype=int
)

# Prediction target
y = df["binding_energy"]

# Save prepared dataset
X.to_csv("processed/ml_features.csv", index=False)

output = X.copy()
output["binding_energy"] = y
output.to_csv("processed/ml_ready_dataset.csv", index=False)

print("ML features prepared successfully!")
print("Input feature shape:", X.shape)
print("Target shape:", y.shape)
print("\nMissing input values:", X.isnull().sum().sum())
print("Missing target values:", y.isnull().sum())
print("\nFeature columns:")
print(X.columns.tolist())
