
import pandas as pd
import matplotlib.pyplot as plt

# Load integrated ML dataset
df = pd.read_csv("processed/ml_dataset.csv")

# 1. Basic dataset information
print("\n========== DATASET INFORMATION ==========")
print("Shape:", df.shape)
print("\nColumns:")
print(df.columns.tolist())

# 2. Binding energy statistics
print("\n========== BINDING ENERGY STATISTICS ==========")
print(df["binding_energy"].describe())

# 3. Average binding energy for each compound
print("\n========== COMPOUND-WISE ANALYSIS ==========")
compound_analysis = df.groupby("compound_name")["binding_energy"].mean()
print(compound_analysis.sort_values())

# 4. Average binding energy for each protein
print("\n========== PROTEIN-WISE ANALYSIS ==========")
protein_analysis = df.groupby("target_gene")["binding_energy"].mean()
print(protein_analysis.sort_values())

# 5. Binding energy comparison chart
plt.figure(figsize=(10, 6))

for compound in df["compound_name"].unique():
    data = df[df["compound_name"] == compound]
    plt.plot(
        data["target_gene"],
        data["binding_energy"],
        marker="o",
        label=compound
    )

plt.title("Compound vs Protein Binding Energy")
plt.xlabel("Target Protein")
plt.ylabel("Binding Energy (kcal/mol)")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig("results/binding_energy_analysis.png")
plt.show()

print("\nAnalysis completed!")
print("Chart saved in results/binding_energy_analysis.png")

# 6. Compound ranking based on average binding energy

print("\n========== COMPOUND RANKING ==========")

ranking = (
    df.groupby("compound_name")["binding_energy"]
    .mean()
    .sort_values()
)

print(ranking)

# Generate bar chart
plt.figure(figsize=(9, 5))

ranking.plot(kind="bar")

plt.title("Average Binding Energy of Compounds")
plt.xlabel("Compounds")
plt.ylabel("Average Binding Energy (kcal/mol)")
plt.xticks(rotation=30)
plt.grid(axis="y")
plt.tight_layout()

plt.savefig("results/compound_ranking.png")
plt.show()
