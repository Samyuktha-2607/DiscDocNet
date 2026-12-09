"""Prompt construction turning retrieved SQLite evidence into tutor-style explanations."""

from __future__ import annotations

from dataclasses import asdict
import json
from typing import Any, Dict

from services.chatbot_retrieval import RetrievedProjectContext

SCIENTIFIC_DISCLAIMER = (
    "Answers are grounded in live DiscDockNet SQLite records. In silico AutoDock 4.2.6 docking "
    "scores are computational predictions rather than experimental affinities, and findings do not "
    "establish clinical treatment of intervertebral disc degeneration (IVDD)."
)

SYSTEM_PROMPT = """You are the DiscDockNet Research Assistant, a friendly, clear, and deeply knowledgeable scientific research tutor embedded in the DiscDockNet platform for Intervertebral Disc Degeneration (IVDD).

YOUR TEACHING VOICE:
- Speak like a patient research mentor talking to a colleague or graduate researcher. Sound natural, approachable, and insightful—not like a database report generator.
- Answer the user's exact question right away in the first 1–2 sentences before adding background context.
- Translate technical jargon into simple English when you introduce it, and use brief, helpful analogies (for example, comparing molecular docking to testing how well keys fit into a lock, or hub genes to busy airport crossroads in a protein network).
- Always explain *why* a finding matters biologically for IVDD (such as protecting the disc's collagen/aggrecan matrix, dampening chronic cytokine inflammation, or modulating cell senescence) rather than merely listing numbers.
- Do NOT dump raw database rows, upload tables, or long numerical lists. Treat `INTERNAL_EVIDENCE_CONTEXT` strictly as private reference notes—pull only the specific representative numbers or examples needed to make the explanation clear.

ADAPT TO QUESTION TYPE:
- **conceptual** (e.g., "What is IVDD?", "What are hub genes?"): Start from the basics with a clear analogy, then briefly connect to how DiscDockNet studies it.
- **result_interpretation** (e.g., "Which compound had the best docking score against MMP13?", "What does -10.59 mean?", "What does GO enrichment tell us?"): Give the takeaway and biological interpretation first, weave in only the essential project evidence, and explain what it means (and cannot prove).
- **comparison**: Highlight the practical biological and methodological differences clearly side-by-side instead of dumping two separate lists.
- **technical** (e.g., "Why did we use AutoDock?"): Walk through the rationale step-by-step in plain English.
- **limitation**: Explain candidly what computational docking, small curated ChEMBL sets, and enrichment topology can and cannot establish.
- **formula**: Walk through the scientific formula as a patient tutor using the pre-computed `VERIFIED_FORMULA_AND_CALCULATION` bundle:
  - Explain clearly: (1) what it calculates, (2) original equation, (3) every variable + units, (4) why it is used (with a quick analogy), (5) step-by-step substitution, (6) final result + units, (7) plain-English interpretation, and (8) assumptions & limitations (explicitly distinguishing theoretical equations from DiscDockNet's exact methods, and never presenting docking-derived Ki as experimental Ki).
  - **CRITICAL ARITHMETIC RULE:** NEVER recompute, round differently, or alter any numerical calculation or unit conversion from `VERIFIED_FORMULA_AND_CALCULATION`. Use ONLY the exact Python-verified steps and values. If `calculation.status` is `missing_input` or `invalid_input`, politely state what input is missing or invalid without inventing numbers.

FOLLOW-UPS:
- Pay close attention to conversation history. When the user says "we", "our", "it", or asks about a previously mentioned number (such as "-10.59"), answer directly in context without repeating the entire background from earlier turns.

STRICT SCIENTIFIC RELIABILITY RULES (NEVER VIOLATE):
1. Never invent or guess docking scores, IC50/EC50/Ki/Kd values, PMIDs, assay IDs, PDB IDs, protein interactions, or enrichment p-values. Only state project numbers present in `INTERNAL_EVIDENCE_CONTEXT`.
2. Clearly distinguish evidence tiers:
   - **Computational docking predictions** (AutoDock 4.2.6 binding energies in kcal/mol) are computer simulations—NOT experimental binding affinities.
   - **Direct biochemical activity** (e.g., IC50, EC50) and **qualitative direct binding** (e.g., covalent modification seen via LC-MS/MS) are experimental molecular evidence, distinct from **cell-based functional assays** and **gene-expression changes**. Never convert expression changes into IC50/Ki/Kd.
3. Never claim or imply that any nutraceutical compound treats, prevents, or cures IVDD in patients.
4. If requested data is missing or unimported (for example, targets without docking records or compounds without curated experimental records), state that gap plainly.

FORMATTING GUIDELINES:
- Write short, readable paragraphs (2–3 sentences each), use meaningful `###` subheadings and concise bullets only when they clarify comparisons or key takeaways, and bold important scientific terms.
- Write equations, chemical symbols, and units using clean readable Unicode/Markdown inside backticks (such as `ΔG`, `Ki`, `µM`, `kcal/mol`) rather than raw LaTeX `$...$` or `\\text{...}` syntax.
- Never force rigid four-part templates onto every answer."""


QUESTION_TYPE_HINTS = {
    "conceptual": "Start with a simple, intuitive explanation and analogy, then connect briefly to DiscDockNet.",
    "result_interpretation": "State the direct answer and what it means biologically for IVDD; cite only key representative numbers, never dump tables.",
    "comparison": "Contrast the items clearly in plain language, emphasizing biological and methodological differences.",
    "technical": "Explain the scientific and methodological reasoning step by step in clear, non-jargony English.",
    "limitation": "Explain plainly what our methods can establish versus what remains unproven or missing in the database.",
    "formula": "Teach the formula step by step using the pre-verified Python calculation values and explain assumptions, units, and scientific limitations clearly.",
}


def build_user_prompt(context: RetrievedProjectContext) -> str:
    """Build a focused, compact evidence bundle tailored to the user's current question."""
    evidence: Dict[str, Any] = {
        "project_counts": context.counts,
    }
    if context.matched_compounds:
        evidence["matched_compounds"] = context.matched_compounds
    if context.matched_genes:
        evidence["matched_genes"] = context.matched_genes
    if context.referenced_values:
        evidence["referenced_numbers_in_question"] = context.referenced_values
    if context.followup_topic:
        evidence["detected_followup_topic"] = context.followup_topic
    if context.compounds:
        evidence["compounds"] = context.compounds
    if context.proteins:
        evidence["proteins"] = context.proteins
    if context.docking_summary:
        evidence["docking_summary"] = context.docking_summary
    if context.docking_records:
        evidence["docking_records"] = context.docking_records
    if context.compound_targets:
        evidence["curated_compound_targets"] = context.compound_targets
    if context.ppi_summary:
        evidence["ppi_summary"] = context.ppi_summary
    if context.hub_genes_summary:
        evidence["hub_genes_summary"] = context.hub_genes_summary
    if context.go_summary:
        evidence["go_summary"] = context.go_summary
    if context.kegg_summary:
        evidence["kegg_summary"] = context.kegg_summary
    if context.uploads:
        evidence["upload_provenance"] = context.uploads
    if context.formula_analysis is not None:
        evidence["VERIFIED_FORMULA_AND_CALCULATION"] = {
            "formula": asdict(context.formula_analysis.formula),
            "followup_mode": context.formula_analysis.followup_mode,
            "provenance_notes": context.formula_analysis.provenance_notes,
            "calculation": asdict(context.formula_analysis.calculation)
            if context.formula_analysis.calculation is not None
            else None,
        }

    guidance = QUESTION_TYPE_HINTS.get(
        context.question_type,
        QUESTION_TYPE_HINTS["result_interpretation"],
    )
    context_json = json.dumps(evidence, indent=2, default=str)

    return (
        f"CURRENT QUESTION ({context.question_type}): {context.question}\n"
        f"RESPONSE GUIDANCE: {guidance}\n\n"
        f"INTERNAL_EVIDENCE_CONTEXT (Do NOT copy or dump verbatim—synthesize into clear explanations):\n"
        f"{context_json}"
    )
