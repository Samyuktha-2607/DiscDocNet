
from urllib.request import urlopen
from pathlib import Path

proteins = {
    "IKBKB": "O14920",
    "IL1B": "P01584",
    "MMP13": "P45452",
    "NLRP3": "Q96P20",
    "SIRT1": "Q96EB6"
}

output_folder = Path("raw/proteins")
output_folder.mkdir(parents=True, exist_ok=True)

fasta_records = []

for gene, accession in proteins.items():

    print(f"\nFetching {gene}...")

    url = f"https://rest.uniprot.org/uniprotkb/{accession}.fasta"

    try:
        with urlopen(url, timeout=30) as response:
            fasta = response.read().decode("utf-8")

        lines = fasta.strip().splitlines()
        sequence = "".join(line.strip() for line in lines[1:])

        if not sequence:
            print("No sequence found!")
            continue

        fasta_records.append(fasta.strip())

        print("UniProt ID:", accession)
        print("Sequence length:", len(sequence))
        print("Sequence:", sequence[:30] + "...")

    except Exception as e:
        print("Error fetching", gene, ":", e)

if fasta_records:
    output_file = output_folder / "docking_target_proteins.fasta"

    output_file.write_text(
        "\n".join(fasta_records) + "\n",
        encoding="utf-8"
    )

    print("\nFASTA file saved:", output_file)
    print("Total proteins downloaded:", len(fasta_records))
