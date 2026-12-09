
import pandas as pd

# Load enhanced dataset
df = pd.read_csv("processed/ml_dataset_enhanced.csv")

# Protein numerical features
protein_features = [
    "sequence_length",
    "isoelectric_point"
]

# Compound chemical descriptors
chemical_features = [
    "compound_molecular_weight",
    "logp",
    "hbd",
    "hba",
    "tpsa",
    "rotatable_bonds"
]

# Amino acid composition
amino_acid_features = [
    col for col in df.columns if col.startswith("AA_")
]

# Categorical features
categorical_features = [
    "compound_name",
    "target_gene"
]

# Combine input features
X = df[
    protein_features +
    chemical_features +
    amino_acid_features +
    categorical_features
].copy()

# One-hot encode categorical features
X = pd.get_dummies(
    X,
    columns=categorical_features,
    dtype=int
)

# Target variable
y = df["binding_energy"]

# Check missing values
print("Missing input values:", X.isnull().sum().sum())
print("Missing target values:", y.isnull().sum())

# Save prepared data
X.to_csv("processed/enhanced_ml_features.csv", index=False)

ready = X.copy()
ready["binding_energy"] = y.values

ready.to_csv(
    "processed/enhanced_ml_ready_dataset.csv",
    index=False
)

print("\nEnhanced ML features prepared!")
print("Input shape:", X.shape)
print("Target shape:", y.shape)
print("Feature count:", X.shape[1])
