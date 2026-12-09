import pandas as pd
from rdkit import Chem
from rdkit.Chem import AllChem, Descriptors

# Load your existing compound dataset
df = pd.read_csv("processed/compounds.csv")

fingerprints = []

for _, row in df.iterrows():

    smiles = row["smiles"]

    # Convert SMILES into a molecular structure
    molecule = Chem.MolFromSmiles(smiles)

    if molecule is None:
        print("Invalid SMILES:", row["name"])
        continue

    # Generate Morgan fingerprint
    fingerprint = AllChem.GetMorganFingerprintAsBitVect(
        molecule,
        radius=2,
        nBits=1024
    )

    # Convert fingerprint into numerical values
    features = list(fingerprint)

    fingerprints.append({
        "compound_name": row["name"],
        **{
            f"FP_{i}": value
            for i, value in enumerate(features)
        }
    })

# Save the fingerprint dataset
result = pd.DataFrame(fingerprints)

result.to_csv(
    "processed/compound_fingerprints.csv",
    index=False
)

print("Fingerprint generation completed!")
print("Dataset shape:", result.shape)
print(result[["compound_name", "FP_0", "FP_1", "FP_2"]])
