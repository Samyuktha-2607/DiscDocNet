
import pandas as pd
from Bio import SeqIO
from Bio.SeqUtils.ProtParam import ProteinAnalysis

fasta_file = "raw/proteins/docking_target_proteins.fasta"

results = []

for record in SeqIO.parse(fasta_file, "fasta"):

    sequence = str(record.seq)
    analysis = ProteinAnalysis(sequence)

    composition = analysis.amino_acids_percent

    features = {
        "protein_id": record.id,
        "sequence_length": len(sequence),
        "molecular_weight": analysis.molecular_weight(),
        "isoelectric_point": analysis.isoelectric_point()
    }

    for amino_acid, percentage in composition.items():
        features[f"AA_{amino_acid}"] = percentage

    results.append(features)

df = pd.DataFrame(results)

df.to_csv(
    "processed/docking_protein_features.csv",
    index=False
)

print("Protein feature extraction completed!")
print("Dataset shape:", df.shape)

print(
    df[[
        "protein_id",
        "sequence_length",
        "molecular_weight",
        "isoelectric_point"
    ]]
)
