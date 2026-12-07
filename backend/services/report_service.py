"""CSV and PDF research report export utilities for DiscDockNet."""

from __future__ import annotations

from collections import Counter
import csv
from datetime import datetime, timezone
import html
from io import BytesIO, StringIO
from typing import List

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from models import (
    Compound,
    CompoundTarget,
    DockingResult,
    GOResult,
    HubGene,
    KEGGResult,
    Protein,
    ProteinInteraction,
)


def export_section_csv(db: Session, section: str) -> tuple[str, str]:
    """Export the requested research module as a CSV string and filename."""
    buf = StringIO()
    writer = csv.writer(buf)

    if section == "compounds":
        writer.writerow(
            [
                "Name",
                "PubChem_CID",
                "Molecular_Formula",
                "Molecular_Weight",
                "SMILES",
                "LogP",
                "HBD",
                "HBA",
                "TPSA",
                "Rotatable_Bonds",
                "Data_Origin",
            ]
        )
        for c in db.query(Compound).order_by(Compound.name).all():
            writer.writerow(
                [
                    c.name,
                    c.pubchem_cid or "",
                    c.molecular_formula or "",
                    c.molecular_weight or "",
                    c.smiles or "",
                    c.logp or "",
                    c.hbd or "",
                    c.hba or "",
                    c.tpsa or "",
                    c.rotatable_bonds or "",
                    c.data_origin,
                ]
            )
        return buf.getvalue(), "discdocknet_compounds.csv"

    if section == "proteins":
        writer.writerow(
            [
                "Gene_Symbol",
                "Protein_Name",
                "UniProt_ID",
                "PDB_ID",
                "Functional_Category",
                "IVDD_Association_Score",
                "Evidence_Source",
                "Data_Origin",
            ]
        )
        for p in db.query(Protein).order_by(Protein.gene_symbol).all():
            writer.writerow(
                [
                    p.gene_symbol,
                    p.protein_name,
                    p.uniprot_id or "",
                    p.pdb_id or "",
                    p.functional_category or "",
                    p.ivdd_association_score if p.ivdd_association_score is not None else "",
                    p.evidence_source or "",
                    p.data_origin,
                ]
            )
        return buf.getvalue(), "discdocknet_proteins.csv"

    if section == "docking":
        writer.writerow(
            [
                "Compound_Name",
                "Target_Gene",
                "Target_Protein",
                "PDB_ID",
                "Docking_Software",
                "Binding_Energy_kcal_mol",
                "RMSD",
                "Ki",
                "Hydrogen_Bonds",
                "Interaction_Details",
                "Status",
            ]
        )
        for d in db.query(DockingResult).order_by(DockingResult.binding_energy).all():
            writer.writerow(
                [
                    d.compound_name,
                    d.target_gene,
                    d.target_protein or "",
                    d.pdb_id or "",
                    d.docking_software,
                    d.binding_energy,
                    d.rmsd if d.rmsd is not None else "",
                    d.inhibition_constant_ki or "",
                    d.hydrogen_bonds or "",
                    d.interaction_details or "",
                    d.status,
                ]
            )
        return buf.getvalue(), "discdocknet_docking_results.csv"

    if section == "hub_genes":
        writer.writerow(
            ["Ranking", "Gene_Symbol", "Protein_Name", "Algorithm", "Centrality_Score", "Degree", "Betweenness", "Closeness"]
        )
        for h in db.query(HubGene).order_by(HubGene.ranking).all():
            writer.writerow(
                [
                    h.ranking,
                    h.gene_symbol,
                    h.protein_name or "",
                    h.algorithm,
                    h.centrality_score,
                    h.degree if h.degree is not None else "",
                    h.betweenness if h.betweenness is not None else "",
                    h.closeness if h.closeness is not None else "",
                ]
            )
        return buf.getvalue(), "discdocknet_hub_genes.csv"

    if section == "go":
        writer.writerow(["Category", "Term_ID", "Term_Name", "Gene_Count", "P_Value", "FDR", "Fold_Enrichment", "Genes", "Source"])
        for g in db.query(GOResult).order_by(GOResult.category, GOResult.p_value).all():
            writer.writerow(
                [
                    g.category,
                    g.term_id,
                    g.term_name,
                    g.gene_count,
                    g.p_value,
                    g.fdr if g.fdr is not None else "",
                    g.fold_enrichment if g.fold_enrichment is not None else "",
                    g.genes or "",
                    g.source,
                ]
            )
        return buf.getvalue(), "discdocknet_go_analysis.csv"

    if section == "kegg":
        writer.writerow(
            ["Pathway_ID", "Pathway_Name", "Category", "Gene_Count", "P_Value", "FDR", "Significant", "Genes", "Source"]
        )
        for k in db.query(KEGGResult).order_by(KEGGResult.p_value).all():
            writer.writerow(
                [
                    k.pathway_id,
                    k.pathway_name,
                    k.category or "",
                    k.gene_count,
                    k.p_value,
                    k.fdr if k.fdr is not None else "",
                    k.is_significant,
                    k.genes or "",
                    k.source,
                ]
            )
        return buf.getvalue(), "discdocknet_kegg_analysis.csv"

    if section == "compound_targets":
        writer.writerow(
            [
                "compound_name",
                "gene_symbol",
                "interaction_type",
                "confidence_score",
                "evidence_source",
                "activity_type",
                "activity_value",
                "activity_units",
                "assay_id",
                "pmid",
                "source_record_id",
            ]
        )
        ct_rows = (
            db.query(CompoundTarget)
            .order_by(
                CompoundTarget.compound_name,
                CompoundTarget.gene_symbol,
                CompoundTarget.id,
            )
            .all()
        )
        for ct in ct_rows:
            writer.writerow(
                [
                    ct.compound_name,
                    ct.gene_symbol,
                    ct.interaction_type if ct.interaction_type is not None else "",
                    ct.confidence_score if ct.confidence_score is not None else "",
                    ct.evidence_source if ct.evidence_source is not None else "",
                    ct.activity_type if ct.activity_type is not None else "",
                    ct.activity_value if ct.activity_value is not None else "",
                    ct.activity_units if ct.activity_units is not None else "",
                    ct.assay_id if ct.assay_id is not None else "",
                    ct.pmid if ct.pmid is not None else "",
                    ct.source_record_id if ct.source_record_id is not None else "",
                ]
            )
        return buf.getvalue(), "discdocknet_compound_targets.csv"

    raise ValueError(f"Unknown export section: {section}")


def _styled_table(data: List[List[str]], col_widths: List[float]) -> Table:
    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f2942")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return table


def generate_research_summary_pdf(db: Session) -> bytes:
    """Build a downloadable PDF research summary strictly reflecting current database state."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, leftMargin=0.6 * inch, rightMargin=0.6 * inch, topMargin=0.6 * inch, bottomMargin=0.6 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DiscTitle", parent=styles["Heading1"], fontSize=15, textColor=colors.HexColor("#0f2942"), spaceAfter=6
    )
    h2_style = ParagraphStyle(
        "DiscH2", parent=styles["Heading2"], fontSize=11.5, textColor=colors.HexColor("#0f766e"), spaceBefore=10, spaceAfter=4
    )
    body_style = ParagraphStyle("DiscBody", parent=styles["Normal"], fontSize=9.2, leading=13)

    compounds = db.query(Compound).order_by(Compound.name).all()
    proteins = db.query(Protein).order_by(Protein.gene_symbol).all()
    ct_rows = (
        db.query(CompoundTarget)
        .order_by(CompoundTarget.compound_name, CompoundTarget.gene_symbol, CompoundTarget.id)
        .all()
    )
    exp_ct_count = sum(1 for row in ct_rows if row.activity_value is not None)
    ct_source_counts = Counter((row.evidence_source or "Imported").strip() for row in ct_rows)
    ct_source_summary = (
        ", ".join(f"{html.escape(src, quote=False)} ({cnt})" for src, cnt in ct_source_counts.most_common(10))
        if ct_source_counts
        else "None imported yet"
    )
    docking = db.query(DockingResult).order_by(DockingResult.binding_energy).all()
    ppi_count = db.query(ProteinInteraction).count()
    hubs = db.query(HubGene).order_by(HubGene.ranking).all()
    go_rows = db.query(GOResult).order_by(GOResult.p_value).all()
    kegg_rows = db.query(KEGGResult).order_by(KEGGResult.p_value).all()

    story = [
        Paragraph(
            "DiscDockNet: Integrated Molecular Docking and Network-Based Analysis Reveals Multitarget Interaction Patterns of Nutraceutical Compounds in Intervertebral Disc Degeneration",
            title_style,
        ),
        Paragraph(
            f"Research Summary Export &bull; Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            body_style,
        ),
        Spacer(1, 8),
        Paragraph(
            "<b>Data Integrity Notice:</b> Reference compounds and IVDD-associated proteins reflect curated literature metadata. "
            "Docking, PPI, hub gene, GO, and KEGG sections report only datasets explicitly imported into DiscDockNet.",
            body_style,
        ),
        Paragraph("1. Summary Metrics", h2_style),
        _styled_table(
            [
                ["Module", "Records Available", "Status"],
                ["Nutraceutical Compounds", str(len(compounds)), "Reference catalog loaded"],
                ["IVDD-Associated Proteins", str(len(proteins)), "Reference catalog loaded"],
                [
                    "Compound-Target Associations",
                    str(len(ct_rows)),
                    f"{exp_ct_count} with experimental activity" if ct_rows else "Compound-target import pending",
                ],
                ["Molecular Docking (AutoDock 4.2.6)", str(len(docking)), "Imported" if docking else "Docking analysis pending"],
                ["PPI Network Edges (STRING)", str(ppi_count), "Imported" if ppi_count else "PPI import pending"],
                ["Hub Genes (cytoHubba)", str(len(hubs)), "Imported" if hubs else "Hub gene import pending"],
                ["Gene Ontology Enrichment", str(len(go_rows)), "Imported" if go_rows else "GO enrichment import pending"],
                ["KEGG Pathway Enrichment", str(len(kegg_rows)), "Imported" if kegg_rows else "KEGG enrichment import pending"],
            ],
            [2.5 * inch, 1.5 * inch, 3.2 * inch],
        ),
        Paragraph("2. Nutraceutical Compounds (Reference Set)", h2_style),
        _styled_table(
            [["Name", "PubChem CID", "Formula", "MW (g/mol)", "LogP / TPSA"]]
            + [
                [
                    c.name,
                    c.pubchem_cid or "-",
                    c.molecular_formula or "-",
                    f"{c.molecular_weight:.2f}" if c.molecular_weight else "-",
                    f"{c.logp} / {c.tpsa}",
                ]
                for c in compounds
            ],
            [1.3 * inch, 1.1 * inch, 1.3 * inch, 1.2 * inch, 2.3 * inch],
        ),
        Paragraph("3. Compound-Target Associations &amp; Experimental Activity Summary", h2_style),
        Paragraph(
            f"<b>Total Associations:</b> {len(ct_rows)} &bull; "
            f"<b>With Experimental Activity:</b> {exp_ct_count} &bull; "
            f"<b>Evidence Sources:</b> {ct_source_summary}",
            body_style,
        ),
        Paragraph("4. IVDD-Associated Proteins (Reference Catalog)", h2_style),
        _styled_table(
            [["Gene", "Protein Name", "UniProt", "PDB", "Category"]]
            + [
                [p.gene_symbol, p.protein_name[:44], p.uniprot_id or "-", p.pdb_id or "N/A", p.functional_category or "-"]
                for p in proteins
            ],
            [0.9 * inch, 2.7 * inch, 0.9 * inch, 0.7 * inch, 2.0 * inch],
        ),
    ]

    story.append(Paragraph("5. Molecular Docking Results", h2_style))
    if docking:
        story.append(
            _styled_table(
                [["Compound", "Target", "PDB", "Binding Energy (kcal/mol)", "RMSD", "H-Bonds"]]
                + [
                    [
                        d.compound_name,
                        d.target_gene,
                        d.pdb_id or "-",
                        f"{d.binding_energy:.2f}" if d.binding_energy is not None else d.status,
                        f"{d.rmsd:.2f}" if d.rmsd is not None else "-",
                        d.hydrogen_bonds or "-",
                    ]
                    for d in docking[:25]
                ],
                [1.1 * inch, 0.9 * inch, 0.7 * inch, 1.5 * inch, 0.8 * inch, 2.2 * inch],
            )
        )
    else:
        story.append(Paragraph("Docking analysis pending. No AutoDock / docking CSV results have been imported yet.", body_style))

    story.append(Paragraph("6. Hub Genes & Functional Enrichment", h2_style))
    if hubs:
        story.append(
            _styled_table(
                [["Rank", "Gene", "Algorithm", "Score"]]
                + [[str(h.ranking), h.gene_symbol, h.algorithm, f"{h.centrality_score:.3f}"] for h in hubs[:15]],
                [0.8 * inch, 1.6 * inch, 1.8 * inch, 3.0 * inch],
            )
        )
    else:
        story.append(Paragraph("Hub gene analysis pending (awaiting Cytoscape / cytoHubba CSV/TSV import).", body_style))

    if kegg_rows:
        story.append(Spacer(1, 6))
        story.append(
            _styled_table(
                [["Pathway ID", "Pathway Name", "Genes", "P-Value", "Significant"]]
                + [
                    [k.pathway_id, k.pathway_name[:42], str(k.gene_count), f"{k.p_value:.2e}", "Yes" if k.is_significant else "No"]
                    for k in kegg_rows[:15]
                ],
                [1.0 * inch, 2.8 * inch, 0.7 * inch, 1.2 * inch, 1.5 * inch],
            )
        )
    else:
        story.append(Paragraph("KEGG pathway enrichment pending (awaiting imported enrichment statistics).", body_style))

    doc.build(story)
    return buffer.getvalue()
