"""Orchestration service connecting DB retrieval, prompt construction, and LLM providers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from services.chatbot_prompt import (
    SCIENTIFIC_DISCLAIMER,
    SYSTEM_PROMPT,
    build_user_prompt,
)
from services.chatbot_retrieval import (
    RetrievedProjectContext,
    SourceCitation,
    retrieve_project_context,
)
from services.formula_assistant import format_formula_tutor_answer
from services.llm_provider import (
    LLMConfigurationError,
    LLMProvider,
    LLMProviderError,
    get_llm_provider,
)


@dataclass
class ChatbotReply:
    """Complete structured answer returned by the chatbot orchestration layer."""

    answer: str
    mode: str  # "llm", "db_fallback_unconfigured", or "db_fallback_error"
    provider: str
    model: str
    configured: bool
    error: Optional[str]
    sources: List[SourceCitation]
    disclaimer: str


def answer_question(
    db: Session,
    question: str,
    history: Optional[List[Dict[str, str]]] = None,
    provider: Optional[LLMProvider] = None,
) -> ChatbotReply:
    """Retrieve live DB context, invoke the configured LLM provider, or fall back tutorially."""
    clean_question = question.strip()
    clean_history = _sanitize_history(history or [])
    context = retrieve_project_context(db, question=clean_question, history=clean_history)

    active_provider = provider or get_llm_provider()
    status = active_provider.get_status()

    # Enforce deterministic validation when a calculation has missing or invalid user inputs.
    if (
        context.formula_analysis is not None
        and context.formula_analysis.calculation is not None
        and context.formula_analysis.calculation.status in {"missing_input", "invalid_input"}
    ):
        return ChatbotReply(
            answer=format_formula_tutor_answer(context.formula_analysis),
            mode="llm" if status.configured else "db_fallback_unconfigured",
            provider=status.provider,
            model=status.model,
            configured=status.configured,
            error=None if status.configured else status.message,
            sources=context.sources,
            disclaimer=SCIENTIFIC_DISCLAIMER,
        )

    if not status.configured:
        fallback = _build_tutor_fallback_answer(
            context=context,
            history=clean_history,
        )
        return ChatbotReply(
            answer=fallback,
            mode="db_fallback_unconfigured",
            provider=status.provider,
            model=status.model,
            configured=False,
            error=status.message,
            sources=context.sources,
            disclaimer=SCIENTIFIC_DISCLAIMER,
        )

    user_prompt = build_user_prompt(context)
    try:
        result = active_provider.generate(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            history=clean_history,
        )
        return ChatbotReply(
            answer=result.text,
            mode="llm",
            provider=result.provider,
            model=result.model,
            configured=True,
            error=None,
            sources=context.sources,
            disclaimer=SCIENTIFIC_DISCLAIMER,
        )
    except (LLMConfigurationError, LLMProviderError) as exc:
        err_msg = str(exc)
        fallback = _build_tutor_fallback_answer(
            context=context,
            history=clean_history,
            provider_error=err_msg,
        )
        return ChatbotReply(
            answer=fallback,
            mode="db_fallback_error",
            provider=status.provider,
            model=status.model,
            configured=(not isinstance(exc, LLMConfigurationError)),
            error=err_msg,
            sources=context.sources,
            disclaimer=SCIENTIFIC_DISCLAIMER,
        )


def _sanitize_history(history: List[Dict[str, str]]) -> List[Dict[str, str]]:
    trimmed = history[-10:]
    cleaned: List[Dict[str, str]] = []
    for item in trimmed:
        role = item.get("role")
        content = (item.get("content") or "").strip()
        if role in {"user", "assistant"} and content:
            cleaned.append({"role": role, "content": content[:3000]})
    return cleaned


def _build_tutor_fallback_answer(
    context: RetrievedProjectContext,
    history: List[Dict[str, str]],
    provider_error: Optional[str] = None,
) -> str:
    """Produce a clear, educational explanation using only live retrieved DB facts."""
    if context.formula_analysis is not None:
        return format_formula_tutor_answer(context.formula_analysis)

    q = context.question.lower()
    c = context.counts
    paragraphs: List[str] = []

    if provider_error:
        paragraphs.append(
            f"*Note: The external LLM provider returned an error ({provider_error}), so this explanation is synthesized directly from live DiscDockNet data.*"
        )

    # 1. Numeric follow-ups (e.g., "What does -10.59 mean?")
    if context.referenced_values and any(v < 0 for v in context.referenced_values):
        return _explain_docking_score_followup(context, paragraphs)

    # 2. Methodology / Why AutoDock
    if "autodock" in q and ("why" in q or "how" in q or context.question_type == "technical"):
        return _explain_why_autodock(context, paragraphs)

    # 3. Docking vs experimental binding comparison
    if (
        "difference between docking" in q
        or ("dock" in q and ("experimental" in q or "binding" in q))
    ) and context.question_type == "comparison":
        return _explain_docking_vs_experimental(context, paragraphs)

    # 4. Limitations
    if "limitations" in context.intents or context.question_type == "limitation":
        return _explain_limitations(context, paragraphs)

    # 5. IVDD conceptual question
    if "intervertebral disc degeneration" in q or re_match_word(q, "ivdd"):
        return _explain_ivdd(context, paragraphs)

    # 6. General molecular docking conceptual question
    if ("what is molecular docking" in q or "explain molecular docking" in q) and not context.matched_genes:
        return _explain_molecular_docking_concept(context, paragraphs)

    # 7. What is DiscDockNet?
    if "what is discdocknet" in q or ("overview" in context.intents and not context.matched_compounds and not context.matched_genes):
        return _explain_discdocknet_overview(context, paragraphs)

    # 8. GO enrichment
    if "go" in context.intents and not context.matched_compounds:
        return _explain_go_enrichment(context, paragraphs)

    # 9. KEGG pathways
    if "kegg" in context.intents and not context.matched_compounds:
        return _explain_kegg_enrichment(context, paragraphs)

    # 10. Hub genes
    if "hub_genes" in context.intents:
        return _explain_hub_genes(context, paragraphs)

    # 11. PPI network
    if "ppi" in context.intents:
        return _explain_ppi_network(context, paragraphs)

    # 12. Docking results (specific compound/target or best score)
    if "docking" in context.intents and context.docking_records:
        return _explain_docking_results(context, paragraphs)

    # 13. Compound–target / entity questions
    if context.compound_targets or context.matched_compounds or context.matched_genes:
        return _explain_entity_evidence(context, paragraphs)

    return _explain_discdocknet_overview(context, paragraphs)


def re_match_word(text: str, word: str) -> bool:
    import re
    return bool(re.search(rf"\b{re.escape(word)}\b", text))


def _explain_discdocknet_overview(context: RetrievedProjectContext, prefix: List[str]) -> str:
    c = context.counts
    comp_names = ", ".join(item["name"] for item in context.compounds) or "our 5 study compounds"
    parts = list(prefix)
    parts.append(
        f"**DiscDockNet** is an integrated research workspace built to investigate how **{c['compounds']} natural nutraceutical compounds** ({comp_names}) might interact with **{c['proteins']} human proteins** involved in **intervertebral disc degeneration (IVDD)**."
    )
    parts.append(
        "Rather than looking at a single computer prediction in isolation, the platform connects four layers of evidence:\n"
        f"- **3D structural docking:** Tests how strongly compounds are predicted to fit into target protein pockets ({c['docking_results']} **AutoDock 4.2.6** simulations currently imported).\n"
        f"- **Verified lab associations:** Stores curated experimental measurements rather than predictions ({c['compound_targets']} verified records currently imported).\n"
        f"- **Protein network & hub analysis:** Maps how our target proteins communicate with each other ({c['ppi_edges']} **PPI edges** and {c['hub_genes_distinct']} ranked **hub genes**).\n"
        f"- **Pathway enrichment:** Summarizes the bigger biological processes triggered by those proteins (**GO** and **KEGG** enrichment)."
    )
    parts.append(
        "By combining structural fit with network centrality and real literature records, DiscDockNet helps prioritize plausible biological hypotheses—while reminding researchers that computer docking alone does not prove a clinical treatment."
    )
    return "\n\n".join(parts)


def _explain_ivdd(context: RetrievedProjectContext, prefix: List[str]) -> str:
    c = context.counts
    parts = list(prefix)
    parts.append(
        "**Intervertebral disc degeneration (IVDD)** is the progressive breakdown of the flexible spinal discs that sit between your vertebrae and act like the spine's shock absorbers."
    )
    parts.append(
        "### What Happens Inside a Degenerating Disc\n"
        "A healthy disc relies on a water-rich gel core (**nucleus pulposus**) supported by structural proteins like **collagen type II** and **aggrecan**. During IVDD, that balance tips toward tissue breakdown: overactive enzymes chew up the **extracellular matrix (ECM)**, inflammatory signals amplify pain and stress, and disc cells become senescent or undergo programmed cell death."
    )
    parts.append(
        f"### How This Connects to DiscDockNet\n"
        f"Our database tracks **{c['proteins']} human target proteins** spanning these exact disease processes—from matrix-degrading enzymes (**MMP13**, **ADAMTS5**, **MMP7**) and structural ECM components (**COL2A1**, **ACAN**) to inflammatory mediators (**TNF**, **IL6**, **IL1B**, **NLRP3**, **IKBKB**) and stress regulators (**SIRT1**, **HIF1A**, **STAT3**, **SOX9**). We study whether nutraceuticals might interact with nodes across this network as research hypotheses, not proven clinical therapies."
    )
    return "\n\n".join(parts)


def _explain_molecular_docking_concept(context: RetrievedProjectContext, prefix: List[str]) -> str:
    c = context.counts
    parts = list(prefix)
    parts.append(
        "**Molecular docking** is a 3D computer simulation that predicts how tightly a small molecule (the **ligand**) can fit inside a target protein's binding pocket (the **receptor**)—much like testing different keys in a 3D lock before ordering physical prototypes."
    )
    parts.append(
        "During docking, software rotates and positions the flexible compound inside a grid around the protein's crystal structure, estimating **hydrogen bonds**, hydrophobic contacts, and an overall **predicted binding energy** (usually reported in **kcal/mol**, where more negative values indicate a more favorable predicted fit)."
    )
    parts.append(
        f"In DiscDockNet, we currently have **{c['docking_results']} AutoDock 4.2.6 docking records**. Think of those scores as a computational prioritization map—not proof that the molecule binds at that strength inside a living cell."
    )
    return "\n\n".join(parts)


def _explain_why_autodock(context: RetrievedProjectContext, prefix: List[str]) -> str:
    ds = context.docking_summary or {}
    targets = ds.get("docked_targets") or []
    parts = list(prefix)
    parts.append(
        "DiscDockNet used **AutoDock 4.2.6** because it provides a transparent, physics-based scoring function specifically well-suited for modeling small polyphenolic nutraceuticals inside experimentally solved protein crystal structures."
    )
    parts.append(
        "### Why It Fits Our Workflow\n"
        "- **Hydrogen-bond and electrostatic detail:** Polyphenols like **Curcumin**, **Quercetin**, and **Resveratrol** rely heavily on hydroxyl hydrogen bonds, which AutoDock 4.2.6 models explicitly alongside rotatable bond flexibility.\n"
        "- **Pose & energy estimates together:** Beyond a single score, it outputs predicted **binding energy (kcal/mol)**, **hydrogen bond counts**, and **interacting amino-acid residues** so we can inspect *where* a ligand sits.\n"
        f"- **Reproducible batch screening:** In our current database, it was applied systematically across **{ds.get('total_records', 0)} compound–target runs**"
        + (f" covering **{', '.join(targets)}**." if targets else ".")
    )
    parts.append(
        "Like any rigid or semi-flexible docking engine, AutoDock 4.2.6 uses simplified solvent and protein-flexibility assumptions—so its rankings are hypotheses to compare against biochemical assays, not replacements for wet-lab measurements."
    )
    return "\n\n".join(parts)


def _explain_docking_score_followup(context: RetrievedProjectContext, prefix: List[str]) -> str:
    parts = list(prefix)
    records = context.docking_records
    if not records:
        val = context.referenced_values[0]
        parts.append(
            f"A docking score like **{val} kcal/mol** represents a predicted free energy of binding from **AutoDock 4.2.6**, though no record in the current database matches that exact number."
        )
        parts.append(
            "In docking, negative **kcal/mol** values reflect energetically favorable binding poses—the more negative the number, the stronger the *predicted* computational fit. Always remember this is an *in silico* estimate rather than a lab-measured **IC50** or **Kd**."
        )
        return "\n\n".join(parts)

    rec = records[0]
    energy = rec.get("binding_energy_kcal_mol")
    hbonds = rec.get("hydrogen_bond_count")
    pdb = rec.get("pdb_id") or "its crystal structure"
    parts.append(
        f"**{energy:.2f} kcal/mol** is the **predicted binding energy** from **AutoDock 4.2.6** for **{rec['compound_name']}** inside **{rec['target_gene']}** (PDB `{pdb}`)."
    )
    hb_note = f", stabilized by **{hbonds} predicted hydrogen bonds**" if hbonds is not None else ""
    parts.append(
        f"### How to Read This Number\n"
        f"In molecular docking, negative energies mean the bound complex is computationally more stable than the separate molecules—so **{energy:.2f} kcal/mol** indicates a relatively strong *predicted* structural fit{hb_note}. Compare it to a **score in a flight simulator**: it tells you how promising a pose looks on screen, not how strongly it inhibits the enzyme in a test tube."
    )
    parts.append(
        f"### Why {rec['target_gene']} Matters—and the Important Caveat\n"
        f"This score is strictly an *in silico* prediction, not an experimentally measured **IC50**, **Ki**, or **Kd**. Notice that docking predictions do not always mirror wet-lab potency across targets, so curated biochemical assays remain essential before drawing biological conclusions."
    )
    return "\n\n".join(parts)


def _explain_docking_results(context: RetrievedProjectContext, prefix: List[str]) -> str:
    parts = list(prefix)
    records = context.docking_records
    top = records[0]
    target = top["target_gene"]
    same_target = [r for r in records if r["target_gene"] == target]

    if len(same_target) >= 2 and (context.matched_genes or len(context.matched_compounds) != 1):
        runner_up = same_target[1]
        parts.append(
            f"In our **AutoDock 4.2.6** simulations against **{target}** (PDB `{top.get('pdb_id') or '-'}'), **{top['compound_name']}** achieved the strongest predicted score at **{top['binding_energy_kcal_mol']:.2f} kcal/mol**, followed by **{runner_up['compound_name']}** at **{runner_up['binding_energy_kcal_mol']:.2f} kcal/mol**."
        )
    else:
        parts.append(
            f"Our strongest retrieved **AutoDock 4.2.6** prediction here is **{top['compound_name']}** with **{top['target_gene']}** (PDB `{top.get('pdb_id') or '-'}`) at **{top['binding_energy_kcal_mol']:.2f} kcal/mol**."
        )

    parts.append(
        "### Why Lower (More Negative) Scores Matter\n"
        "Docking scores estimate binding free energy in **kcal/mol**—more negative values reflect tighter predicted pocket complementarity and stabilizing contacts (such as hydrogen bonds). Targeting **MMP13**, for instance, is biologically relevant in IVDD because MMP13 breaks down **type II collagen**, accelerating disc matrix loss."
    )

    extra_note = (
        "Remember that docking scores are **computational predictions**, not experimentally measured affinities."
    )
    matching_exp = [ct for ct in context.compound_targets if ct["gene_symbol"] == target]
    if matching_exp:
        ct = matching_exp[0]
        if ct.get("activity_type") and ct.get("activity_value") is not None:
            extra_note += (
                f" For example, in our curated experimental records, **{ct['compound_name']}**—not necessarily the top docking scorer—has a measured **{ct['activity_type']} = {ct['activity_value']} {ct.get('activity_units') or ''}** against **{ct['gene_symbol']}** ({ct.get('evidence_source')}, PMID `{ct.get('pmid')}`), highlighting why predictions and lab experiments must stay separate."
            )
    undocked = context.docking_summary.get("targets_without_docking_records") or []
    if undocked:
        extra_note += f" Note also that {len(undocked)} cataloged IVDD proteins ({', '.join(undocked)}) do not yet have docking records."

    parts.append(f"### Scientific Interpretation\n{extra_note}")
    return "\n\n".join(parts)


def _explain_ppi_network(context: RetrievedProjectContext, prefix: List[str]) -> str:
    ppi = context.ppi_summary
    parts = list(prefix)
    if not ppi or ppi.get("total_edges", 0) == 0:
        parts.append("No protein–protein interaction (PPI) edges are currently imported into DiscDockNet, so the network topology cannot be analyzed yet.")
        return "\n\n".join(parts)

    top_nodes = [n["gene_symbol"] for n in ppi.get("top_connected_proteins", [])[:4]]
    parts.append(
        f"Think of our **protein–protein interaction (PPI) network** like a cellular communication map: it shows which of our **{ppi.get('connected_proteins', 0)} connected IVDD proteins** work together, across **{ppi['total_edges']} functional and physical interaction links** imported from **{ppi.get('source', 'STRING')}**."
    )
    if top_nodes:
        parts.append(
            f"### What the Network Reveals\n"
            f"Proteins like **{', '.join(top_nodes)}** sit near the center of this map with the highest number of connections. Biologically, that tells us disc degeneration is driven by tightly coupled signaling crosstalk—especially between inflammatory cytokines and matrix-remodeling enzymes—rather than isolated single-gene defects."
        )
    isolated = ppi.get("isolated_catalog_proteins") or []
    caveat = "Because PPI edges combine evidence channels (such as co-expression, curated pathways, and text mining), a connection shows biological association rather than proving direct physical contact or that a nutraceutical interrupts that edge."
    if isolated:
        caveat += f" Additionally, {', '.join(isolated)} currently have no imported edges in this subset."
    parts.append(caveat)
    return "\n\n".join(parts)


def _explain_hub_genes(context: RetrievedProjectContext, prefix: List[str]) -> str:
    hg = context.hub_genes_summary
    parts = list(prefix)
    parts.append(
        "**Hub genes** are the most highly connected, influential nodes inside a biological network—like busy **airport hubs** where if you disrupt traffic at one major airport, delays ripple across the whole system."
    )
    if not hg or hg.get("total_records", 0) == 0:
        parts.append(
            "No cytoHubba hub gene rankings are currently imported into DiscDockNet, so project-specific hub rankings are not yet available."
        )
        return "\n\n".join(parts)

    top = [h["gene_symbol"] for h in hg.get("top_hub_genes", [])[:3]]
    algs = hg.get("algorithms") or []
    parts.append(
        f"### What Our Results Show\n"
        f"Using **cytoHubba** across **{len(algs)} centrality metrics** ({', '.join(algs)}), we ranked **{hg.get('distinct_genes', 0)} proteins**. "
        + (f"At the top of our primary ranking sit **{', '.join(top)}**, meaning they act as central signaling bottlenecks linking inflammation and disc matrix breakdown in our network." if top else "")
    )
    parts.append(
        "High centrality highlights network importance *within the selected gene set*; it helps prioritize candidate targets for follow-up, but does not by itself prove a gene is druggable or clinically causal."
    )
    return "\n\n".join(parts)


def _explain_go_enrichment(context: RetrievedProjectContext, prefix: List[str]) -> str:
    go = context.go_summary
    parts = list(prefix)
    parts.append(
        "**Gene Ontology (GO) enrichment** asks what biological 'job descriptions' show up far more often than expected by random chance across our target genes—grouping them by **Biological Process (BP)**, **Molecular Function (MF)**, and **Cellular Component (CC)**."
    )
    if not go or go.get("total_records", 0) == 0:
        parts.append("No GO enrichment results are currently imported in DiscDockNet.")
        return "\n\n".join(parts)

    themes = go.get("key_biological_themes") or []
    theme_names = [t["example_term_name"] for t in themes[:3]]
    parts.append(
        f"### What DiscDockNet's GO Results Indicate\n"
        f"Out of **{go.get('total_records', 0)} evaluated GO terms** ({go.get('significant_total', 0)} statistically significant, primarily in **Biological Process**), our gene set concentrates heavily around disc-degeneration biology"
        + (f"—highlighting processes such as **{', '.join(theme_names)}**." if theme_names else ".")
    )
    parts.append(
        "### Why This Matters for IVDD & Key Caveat\n"
        "Seeing enrichment in **extracellular matrix** remodeling and **inflammatory/cytokine signaling** confirms that our target set reflects two core pillars of IVDD pathology: structural disc breakdown and chronic inflammation. However, GO enrichment is an over-representation test on a pre-selected target set against a background list—it confirms biological coherence, **not causality** or therapeutic benefit."
    )
    return "\n\n".join(parts)


def _explain_kegg_enrichment(context: RetrievedProjectContext, prefix: List[str]) -> str:
    kegg = context.kegg_summary
    parts = list(prefix)
    parts.append(
        "**KEGG pathway enrichment** maps our target proteins onto known biochemical signaling cascades (like wiring diagrams inside the cell) to see which pathways are statistically over-represented."
    )
    if not kegg or kegg.get("total_records", 0) == 0:
        parts.append("No KEGG pathway results are currently imported in DiscDockNet.")
        return "\n\n".join(parts)

    examples = [p["pathway_name"] for p in kegg.get("top_significant_examples", [])[:3]]
    parts.append(
        f"### Key Findings in DiscDockNet\n"
        f"Of **{kegg.get('total_records', 0)} evaluated pathways**, **{kegg.get('significant_total', 0)} reached statistical significance**"
        + (f" (for example, **{', '.join(examples)}**)." if examples else ".")
        + " Notice that infectious or immune pathway names in KEGG often appear because they share core human inflammatory nodes (like **TNF**, **IL6**, **IL1B**, **IKBKB**, and **STAT3**) that also drive sterile disc inflammation."
    )
    parts.append(
        "KEGG enrichment reveals shared pathway architecture across our targets, rather than proving that any nutraceutical shuts down those pathways *in vivo*."
    )
    return "\n\n".join(parts)


def _explain_docking_vs_experimental(context: RetrievedProjectContext, prefix: List[str]) -> str:
    c = context.counts
    parts = list(prefix)
    parts.append(
        "**Molecular docking** is a *computer prediction* of how a compound might fit into a protein's 3D structure, whereas **experimental binding or activity** comes from physical wet-lab measurements on real molecules or cells."
    )
    parts.append(
        "### Understanding the Evidence Ladder\n"
        "- **In silico docking (kcal/mol):** A 'virtual test drive' (**AutoDock 4.2.6** in DiscDockNet) predicting pose geometry and free energy—useful for prioritization, but never a lab measurement.\n"
        "- **Direct biochemical activity (IC50, EC50, Ki, Kd):** Quantitative lab assays using purified proteins, showing actual enzyme inhibition or activation concentration.\n"
        "- **Direct qualitative binding:** Physical binding proof (such as **LC-MS/MS** showing covalent attachment) without a numerical potency value.\n"
        "- **Cell-based functional or gene-expression evidence:** Downstream changes in cell behavior or mRNA/protein levels, which can happen indirectly and cannot be converted into IC50 or Kd values."
    )
    sample_exp = context.compound_targets[:2]
    sample_note = ""
    if sample_exp:
        ct = sample_exp[0]
        if ct.get("activity_type") and ct.get("activity_value") is not None:
            sample_note = f" For instance, we keep our {c['docking_results']} AutoDock predictions completely separate from curated ChEMBL records like **{ct['compound_name']}–{ct['gene_symbol']}** ({ct['activity_type']} = {ct['activity_value']} {ct.get('activity_units') or ''}, PMID `{ct.get('pmid')}`)."
    parts.append(
        f"In DiscDockNet, keeping those layers strictly separated prevents mistaking a computational docking rank for verified biochemical potency.{sample_note}"
    )
    return "\n\n".join(parts)


def _explain_entity_evidence(context: RetrievedProjectContext, prefix: List[str]) -> str:
    parts = list(prefix)
    comps = ", ".join(context.matched_compounds) or "these compounds"
    genes = ", ".join(context.matched_genes) or "the queried targets"

    if context.compound_targets:
        ct = context.compound_targets[0]
        if ct.get("activity_type") and ct.get("activity_value") is not None:
            parts.append(
                f"For **{ct['compound_name']}** and **{ct['gene_symbol']}**, DiscDockNet holds curated experimental evidence of **{ct.get('interaction_type') or 'direct activity'}** (**{ct['activity_type']} = {ct['activity_value']} {ct.get('activity_units') or ''}**, from {ct.get('evidence_source')}, PMID `{ct.get('pmid')}`)."
            )
        else:
            parts.append(
                f"For **{ct['compound_name']}** and **{ct['gene_symbol']}**, DiscDockNet includes curated **qualitative direct-binding** evidence (**{ct.get('interaction_type')}**, PMID `{ct.get('pmid')}`), with no numerical IC50/Ki value reported in that source."
            )
    else:
        parts.append(
            f"DiscDockNet currently has **no curated experimental compound–target association records** linking **{comps}** and **{genes}**—which means that pair has not been verified in our curated ChEMBL/PubMed import, rather than proving zero interaction."
        )

    if context.docking_records:
        top = context.docking_records[0]
        parts.append(
            f"On the computational side, **AutoDock 4.2.6** predicts a binding energy of **{top['binding_energy_kcal_mol']:.2f} kcal/mol** between **{top['compound_name']}** and **{top['target_gene']}** (PDB `{top.get('pdb_id') or '-'}`). As always, docking scores are structural predictions and not experimental affinities."
        )
    elif context.matched_genes:
        undocked = context.docking_summary.get("targets_without_docking_records") or []
        missing_targets = [g for g in context.matched_genes if g in undocked]
        if missing_targets:
            parts.append(
                f"Note that **{', '.join(missing_targets)}** currently has no imported AutoDock 4.2.6 docking records in DiscDockNet."
            )
    return "\n\n".join(parts)


def _explain_limitations(context: RetrievedProjectContext, prefix: List[str]) -> str:
    c = context.counts
    ds = context.docking_summary or {}
    undocked = ds.get("targets_without_docking_records") or []
    parts = list(prefix)
    parts.append(
        "DiscDockNet is designed for **hypothesis generation and target prioritization**, so it is important to be clear about what our methods can and cannot establish."
    )
    parts.append(
        "### Key Scientific & Dataset Limitations\n"
        f"- **Predictions aren't lab measurements:** All **{c['docking_results']} docking scores** come from **AutoDock 4.2.6** simulations, which simplify protein flexibility and water solvation and cannot substitute for biochemical kinetics or cellular assays.\n"
        f"- **Incomplete target docking coverage:** Docking currently covers **{len(ds.get('docked_targets', []))} targets**, whereas **{len(undocked)} cataloged IVDD proteins** ({', '.join(undocked) or 'none'}) have no imported docking simulations.\n"
        f"- **Small curated experimental dataset:** Only **{c['compound_targets']} verified compound–target associations** ({c['compound_targets_with_activity']} with quantitative IC50/EC50 values and {c['compound_targets'] - c['compound_targets_with_activity']} qualitative covalent-binding record) are imported so far; unimported pairs are simply unverified.\n"
        "- **No clinical or delivery proof:** Network hubs, GO/KEGG enrichment, and in vitro enzyme assays do not account for oral bioavailability, disc tissue penetration (which is largely avascular), metabolism, or clinical safety—so none of these findings claim that any compound treats or cures IVDD."
    )
    return "\n\n".join(parts)
