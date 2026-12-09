"""Natural-language routing, DB parameter lookup, and tutor explanation builder for formulas."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from models import Compound, CompoundTarget, DockingResult, Protein, ProteinInteraction
from services.formula_calculator import (
    CalculationResult,
    STANDARD_TEMP_K,
    calculate_benjamini_hochberg,
    calculate_closeness_centrality,
    calculate_clustering_coefficient,
    calculate_degree_centrality,
    calculate_delta_g_from_ki,
    calculate_hypergeometric_ora,
    calculate_ki_from_delta_g,
    calculate_network_density,
    calculate_probability,
    calculate_summary_statistics,
    convert_concentration_units,
)
from services.formula_catalog import FORMULA_CATALOG, FormulaSpec


@dataclass
class FormulaAnalysis:
    """Bundled formula specification, Python calculation result, and pedagogical mode."""

    formula: FormulaSpec
    calculation: Optional[CalculationResult]
    followup_mode: Optional[str]  # None, "why_used", "provenance", "simpler", "another_example"
    provenance_notes: List[str]
    db_sources_used: List[str]


def detect_formula_analysis(
    db: Session,
    question: str,
    history: Optional[List[Dict[str, str]]] = None,
) -> Optional[FormulaAnalysis]:
    """Return FormulaAnalysis when question asks about a scientific formula, math, or follow-up."""
    history_list = history or []
    q = question.strip()
    q_lower = q.lower()

    formula_id = _match_formula_id(q_lower)
    followup_mode = _detect_formula_followup_mode(q_lower)

    if formula_id is None and history_list:
        prev_formula_id = _find_recent_formula_in_history(history_list)
        if prev_formula_id and (followup_mode is not None or _looks_like_parameter_followup(q_lower)):
            formula_id = prev_formula_id

    if formula_id is None:
        return None

    spec = FORMULA_CATALOG[formula_id]
    provenance_notes: List[str] = []
    db_sources_used: List[str] = []

    if followup_mode == "provenance":
        provenance_notes, db_sources_used = _resolve_number_provenance(db, q, history_list, spec)
        return FormulaAnalysis(
            formula=spec,
            calculation=None,
            followup_mode="provenance",
            provenance_notes=provenance_notes,
            db_sources_used=db_sources_used,
        )

    if followup_mode in {"why_used", "simpler"}:
        return FormulaAnalysis(
            formula=spec,
            calculation=None,
            followup_mode=followup_mode,
            provenance_notes=provenance_notes,
            db_sources_used=db_sources_used,
        )

    calculation = _run_calculation_for_formula(
        db=db,
        spec=spec,
        question=q,
        history=history_list,
        want_another_example=(followup_mode == "another_example"),
        provenance_notes=provenance_notes,
        db_sources_used=db_sources_used,
    )

    return FormulaAnalysis(
        formula=spec,
        calculation=calculation,
        followup_mode=followup_mode,
        provenance_notes=provenance_notes,
        db_sources_used=db_sources_used,
    )


def _match_formula_id(q_lower: str) -> Optional[str]:
    """Match specific mathematical/scientific formula or calculation intents cleanly."""
    # Direct unit conversion checks
    if re.search(
        r"\b(convert|conversion)\b.*\b(nm|um|µm|mm|m|pm|molar|micromolar|nanomolar|millimolar)\b",
        q_lower,
    ) or re.search(r"\b[-+]?\d+(?:\.\d+)?\s*(?:nm|um|µm|mm|pm)\s+(?:to|into|in)\s+(?:nm|um|µm|mm|m|pm)\b", q_lower):
        # Do not steal "calculate delta g for Ki = 10 nM"
        if "delta g" not in q_lower and "Δg".lower() not in q_lower and "rt ln" not in q_lower:
            return "concentration_unit_conversion"

    # Explicit ΔG = RT ln(Ki) vs Ki = exp(ΔG / RT)
    if any(k in q_lower for k in ["rt ln", "rtln", "calculate delta g", "calculate δg", "calculate dg", "explain delta g", "explain δg"]):
        return "binding_energy_delta_g"
    if re.search(r"\b(?:δg|dg|delta\s*g)\s*=", q_lower) and "ki =" not in q_lower:
        return "binding_energy_delta_g"

    if any(k in q_lower for k in ["calculate ki", "compute ki", "find ki", "estimate ki", "ki from", "ki if", "exp(δg", "exp(dg", "ki formula", "ki = exp"]):
        return "inhibition_constant_ki"
    if re.search(r"\bki\b", q_lower) and any(w in q_lower for w in ["formula", "equation", "calculate", "compute", "estimate", "kcal/mol", "explain"]):
        return "inhibition_constant_ki"
    if re.search(r"(?:δg|dg|delta\s*g).{0,25}(?:rt\s*ln|exp)", q_lower):
        return "binding_energy_delta_g" if "ln" in q_lower else "inhibition_constant_ki"

    # Enrichment formulas
    if any(k in q_lower for k in ["benjamini", "hochberg", "false discovery rate", "fdr correction", "fdr formula", "adjusted p-value", "adjusted p value"]):
        return "benjamini_hochberg_fdr"
    if any(k in q_lower for k in ["hypergeometric", "over-representation", "overrepresentation", "ora formula", "ora p-value", "enrichment p-value", "enrichment p value", "how the enrichment p-value is calculated"]):
        return "hypergeometric_ora"

    # PPI Network formulas
    if "network density" in q_lower or "graph density" in q_lower or ("density" in q_lower and ("node" in q_lower or "edge" in q_lower or "ppi" in q_lower or "formula" in q_lower or "calculate" in q_lower)):
        return "network_density"
    if "clustering coefficient" in q_lower or ("clustering" in q_lower and ("formula" in q_lower or "calculate" in q_lower or "neighbor" in q_lower or "what is" in q_lower)):
        return "clustering_coefficient"
    if "degree centrality" in q_lower or ("degree" in q_lower and ("centrality" in q_lower or "formula" in q_lower or "calculate" in q_lower)):
        return "degree_centrality"
    if "betweenness centrality" in q_lower or ("betweenness" in q_lower and any(w in q_lower for w in ["what is", "explain", "formula", "calculate", "mean"])):
        return "betweenness_centrality"
    if "closeness centrality" in q_lower or ("closeness" in q_lower and any(w in q_lower for w in ["what is", "explain", "formula", "calculate", "mean"])):
        return "closeness_centrality"

    # Statistics
    if "standard deviation" in q_lower or "std dev" in q_lower or "stdev" in q_lower:
        return "standard_deviation"
    if re.search(r"\b(calculate|compute|what is|explain)\b.*\bmean\b", q_lower) and "what does" not in q_lower:
        return "sample_mean"
    if re.search(r"\b(calculate|compute|what is|explain)\b.*\bprobability\b", q_lower):
        return "probability_basics"
    if "statistical significance" in q_lower or ("p-value" in q_lower and any(w in q_lower for w in ["what is", "explain", "biological", "significance", "threshold", "alpha"])):
        return "statistical_significance"

    return None


def _detect_formula_followup_mode(q_lower: str) -> Optional[str]:
    if any(k in q_lower for k in ["why do we use this formula", "why use this formula", "why is this formula used", "why use it"]):
        return "why_used"
    if any(k in q_lower for k in ["where did this number come from", "where did that number come from", "where does this number come from", "source of this number"]):
        return "provenance"
    if any(k in q_lower for k in ["explain it more simply", "explain more simply", "simpler terms", "in simple terms", "simplify", "like i'm", "plain english"]):
        return "simpler"
    if any(k in q_lower for k in ["another example", "different example", "new example", "solve another", "one more example"]):
        return "another_example"
    return None


def _looks_like_parameter_followup(q_lower: str) -> bool:
    return bool(re.search(r"\b(?:what if|try|now with|using|with)\b.*[-+]?\d", q_lower))


def _find_recent_formula_in_history(history: List[Dict[str, str]]) -> Optional[str]:
    signatures = [
        ("inhibition_constant_ki", ["exp(δg", "exp(Δg", "ki = exp", "inhibition / dissociation constant", "kcal/mol)"]),
        ("binding_energy_delta_g", ["rt · ln(ki)", "rt ln(ki)", "gibbs binding free energy"]),
        ("concentration_unit_conversion", ["1 m = 10³ mm", "concentration unit conversion"]),
        ("hypergeometric_ora", ["hypergeometric", "c(k, i)", "over-representation analysis"]),
        ("benjamini_hochberg_fdr", ["benjamini", "fdr_(i)", "false discovery rate"]),
        ("network_density", ["2 · e", "network density", "ppi network density"]),
        ("degree_centrality", ["c_d(v)", "degree centrality"]),
        ("betweenness_centrality", ["betweenness centrality", "σ_{st}"]),
        ("closeness_centrality", ["closeness centrality", "c_c(v)"]),
        ("clustering_coefficient", ["clustering coefficient", "c_i = (2"]),
        ("standard_deviation", ["standard deviation", "n − 1"]),
        ("sample_mean", ["arithmetic mean", "x̄ = (1 / n)"]),
        ("probability_basics", ["classical probability", "p(a) = favorable"]),
        ("statistical_significance", ["statistical significance", "reject h₀"]),
    ]
    for turn in reversed(history[-6:]):
        text_lower = (turn.get("content") or "").lower()
        for fid, markers in signatures:
            if any(m.lower() in text_lower for m in markers):
                return fid
    return None


def _is_worked_example_request(q_lower: str) -> bool:
    return any(
        k in q_lower
        for k in ["example", "walk through", "walkthrough", "how is it calculated", "how the enrichment p-value is calculated", "how it works", "demonstrate", "sample"]
    )


def _wants_calculation_execution(q_lower: str) -> bool:
    return any(
        k in q_lower
        for k in [
            "calculate",
            "compute",
            "convert",
            "solve",
            "find ",
            "what is the",
            "if ",
            "for ",
            "given ",
            "using ",
            "with ",
        ]
    )


def _run_calculation_for_formula(
    db: Session,
    spec: FormulaSpec,
    question: str,
    history: List[Dict[str, str]],
    want_another_example: bool,
    provenance_notes: List[str],
    db_sources_used: List[str],
) -> Optional[CalculationResult]:
    q_lower = question.lower()
    fid = spec.formula_id

    if fid == "inhibition_constant_ki":
        if want_another_example:
            # Pick a distinct real docking record from DiscDockNet if possible
            rows = db.query(DockingResult).order_by(DockingResult.binding_energy.asc()).all()
            if len(rows) >= 2:
                rec = rows[1]
                note = f"Retrieved from DiscDockNet docking_results: {rec.compound_name}–{rec.target_gene} (PDB {rec.pdb_id or '-'})"
                provenance_notes.append(note)
                db_sources_used.append("DockingResult")
                return calculate_ki_from_delta_g(rec.binding_energy, STANDARD_TEMP_K, source_note=note)
            res = calculate_ki_from_delta_g(-8.69, STANDARD_TEMP_K, source_note="Illustrative example")
            res.is_illustrative_example = True
            return res

        temp_k = _extract_temperature_k(question)
        delta_g = _extract_delta_g(question)
        source_note = ""
        if delta_g is None:
            # Check if a compound and target were explicitly named -> fetch from DB dynamically
            comp_name, gene_sym = _find_single_compound_and_gene(db, question)
            if comp_name or gene_sym:
                q_db = db.query(DockingResult)
                if comp_name:
                    q_db = q_db.filter(DockingResult.compound_name == comp_name)
                if gene_sym:
                    q_db = q_db.filter(DockingResult.target_gene == gene_sym)
                rec = q_db.order_by(DockingResult.binding_energy.asc()).first()
                if rec and rec.binding_energy is not None:
                    delta_g = rec.binding_energy
                    source_note = f"Retrieved from DiscDockNet docking_results: {rec.compound_name}–{rec.target_gene} (PDB {rec.pdb_id or '-'})"
                    provenance_notes.append(source_note)
                    db_sources_used.append("DockingResult")

        if delta_g is not None:
            # Check if this exact energy appears in DiscDockNet docking_results for helpful context
            if not source_note:
                matching = (
                    db.query(DockingResult)
                    .filter(DockingResult.binding_energy.between(delta_g - 0.02, delta_g + 0.02))
                    .all()
                )
                if matching:
                    pairs = ", ".join(f"{m.compound_name}–{m.target_gene}" for m in matching[:3])
                    source_note = f"Matches DiscDockNet AutoDock 4.2.6 record(s): {pairs}"
                    provenance_notes.append(source_note)
                    db_sources_used.append("DockingResult")
            return calculate_ki_from_delta_g(delta_g, temp_k, source_note=source_note)

        if _is_worked_example_request(q_lower):
            res = calculate_ki_from_delta_g(-8.14, STANDARD_TEMP_K, source_note="Illustrative worked example")
            res.is_illustrative_example = True
            return res

        if _wants_calculation_execution(q_lower):
            return calculate_ki_from_delta_g(None, temp_k)
        # Pure conceptual explanation of formula without requested numbers: provide an illustrative calculation step
        res = calculate_ki_from_delta_g(-10.59, STANDARD_TEMP_K, source_note="Illustrative example")
        res.is_illustrative_example = True
        return res

    if fid == "binding_energy_delta_g":
        if want_another_example:
            res = calculate_delta_g_from_ki(1.4, "µM", STANDARD_TEMP_K)
            res.is_illustrative_example = True
            return res
        temp_k = _extract_temperature_k(question)
        val, unit = _extract_concentration(question)
        if val is not None and unit is not None:
            return calculate_delta_g_from_ki(val, unit, temp_k)
        if _is_worked_example_request(q_lower) or not _wants_calculation_execution(q_lower):
            res = calculate_delta_g_from_ki(17.28, "nM", STANDARD_TEMP_K)
            res.is_illustrative_example = True
            return res
        return calculate_delta_g_from_ki(None, "nM", temp_k)

    if fid == "concentration_unit_conversion":
        if want_another_example:
            res = convert_concentration_units(23.6, "µM", "nM")
            res.is_illustrative_example = True
            return res
        val, from_u, to_u = _extract_conversion_params(question)
        if val is not None and from_u is not None:
            return convert_concentration_units(val, from_u, to_u)
        if _is_worked_example_request(q_lower) or not _wants_calculation_execution(q_lower):
            res = convert_concentration_units(8460.0, "nM", "µM")
            res.is_illustrative_example = True
            return res
        return convert_concentration_units(None, None, None)

    if fid == "network_density":
        if want_another_example:
            res = calculate_network_density(10, 20, source_note="Illustrative example")
            res.is_illustrative_example = True
            return res
        n_val, e_val = _extract_nodes_and_edges(question)
        source_note = ""
        if n_val is None and e_val is None and any(k in q_lower for k in ["our ", "discdocknet", "ppi network"]):
            edges = db.query(ProteinInteraction).all()
            if edges:
                distinct_nodes = len({e.protein_a for e in edges} | {e.protein_b for e in edges})
                n_val = distinct_nodes
                e_val = len(edges)
                source_note = f"Retrieved from DiscDockNet protein_interactions ({n_val} connected nodes, {e_val} edges)"
                provenance_notes.append(source_note)
                db_sources_used.append("ProteinInteraction")
        if n_val is not None or e_val is not None:
            return calculate_network_density(n_val, e_val, source_note=source_note)
        if _is_worked_example_request(q_lower) or not _wants_calculation_execution(q_lower):
            res = calculate_network_density(14, 69, source_note="Illustrative example")
            res.is_illustrative_example = True
            return res
        return calculate_network_density(None, None)

    if fid == "hypergeometric_ora":
        if want_another_example:
            res = calculate_hypergeometric_ora(20000, 180, 14, 5, is_example=True)
            return res
        params = _extract_hypergeometric_params(question)
        if params is not None:
            return calculate_hypergeometric_ora(*params, is_example=False)
        if _is_worked_example_request(q_lower) or not _wants_calculation_execution(q_lower):
            return calculate_hypergeometric_ora(1896, 45, 14, 4, is_example=True)
        return calculate_hypergeometric_ora(None, None, None, None)

    if fid == "benjamini_hochberg_fdr":
        if want_another_example:
            return calculate_benjamini_hochberg([0.0005, 0.008, 0.032, 0.14, 0.52], alpha=0.05, is_example=True)
        p_vals = _extract_p_values_list(question)
        if p_vals is not None:
            return calculate_benjamini_hochberg(p_vals, alpha=0.05, is_example=False)
        if _is_worked_example_request(q_lower) or not _wants_calculation_execution(q_lower):
            return calculate_benjamini_hochberg([0.001, 0.012, 0.045, 0.30], alpha=0.05, is_example=True)
        return calculate_benjamini_hochberg(None)

    if fid == "degree_centrality":
        if want_another_example:
            res = calculate_degree_centrality(13, 14)
            res.is_illustrative_example = True
            return res
        deg, nodes = _extract_degree_and_nodes(question)
        if deg is not None or nodes is not None:
            return calculate_degree_centrality(deg, nodes)
        if _is_worked_example_request(q_lower) or not _wants_calculation_execution(q_lower):
            res = calculate_degree_centrality(13, 14)
            res.is_illustrative_example = True
            return res
        return calculate_degree_centrality(None, None)

    if fid == "closeness_centrality":
        if want_another_example:
            res = calculate_closeness_centrality(5, 6.0)
            res.is_illustrative_example = True
            return res
        nodes, dist_sum = _extract_closeness_params(question)
        if nodes is not None or dist_sum is not None:
            return calculate_closeness_centrality(nodes, dist_sum)
        if _is_worked_example_request(q_lower) or not _wants_calculation_execution(q_lower):
            res = calculate_closeness_centrality(14, 15.0)
            res.is_illustrative_example = True
            return res
        return calculate_closeness_centrality(None, None)

    if fid == "clustering_coefficient":
        if want_another_example:
            res = calculate_clustering_coefficient(4, 3)
            res.is_illustrative_example = True
            return res
        k_val, e_val = _extract_clustering_params(question)
        if k_val is not None or e_val is not None:
            return calculate_clustering_coefficient(k_val, e_val)
        if _is_worked_example_request(q_lower) or not _wants_calculation_execution(q_lower):
            res = calculate_clustering_coefficient(5, 6)
            res.is_illustrative_example = True
            return res
        return calculate_clustering_coefficient(None, None)

    if fid in {"sample_mean", "standard_deviation"}:
        mode = "mean" if fid == "sample_mean" else "sd"
        if want_another_example:
            res = calculate_summary_statistics([-8.33, -5.96, -5.93, -5.87, -5.63], mode=mode)
            res.is_illustrative_example = True
            return res
        vals = _extract_number_list(question)
        if vals:
            return calculate_summary_statistics(vals, mode=mode)
        if _is_worked_example_request(q_lower) or not _wants_calculation_execution(q_lower):
            res = calculate_summary_statistics([-10.59, -8.69, -8.45, -8.14, -7.59], mode=mode)
            res.is_illustrative_example = True
            return res
        return calculate_summary_statistics(None, mode=mode)

    if fid == "probability_basics":
        if want_another_example:
            res = calculate_probability(3, 14)
            res.is_illustrative_example = True
            return res
        fav, tot = _extract_probability_params(question)
        if fav is not None or tot is not None:
            return calculate_probability(fav, tot)
        if _is_worked_example_request(q_lower) or not _wants_calculation_execution(q_lower):
            res = calculate_probability(4, 14)
            res.is_illustrative_example = True
            return res
        return calculate_probability(None, None)

    # Conceptual-heavy formulas without single arithmetic calculator (betweenness_centrality, statistical_significance)
    return None


def _extract_temperature_k(question: str) -> float:
    m = re.search(r"(?:at\s+|t\s*=\s*|temperature\s*(?:is|=|of)?\s*)(-?\d+(?:\.\d+)?)\s*k\b", question, flags=re.IGNORECASE)
    if m:
        return float(m.group(1))
    return STANDARD_TEMP_K


def _extract_delta_g(question: str) -> Optional[float]:
    # Prefer numbers paired with kcal/mol or delta G / docking energy
    m1 = re.search(r"([-+]?\d+(?:\.\d+)?)\s*kcal\s*/\s*mol", question, flags=re.IGNORECASE)
    if m1:
        return float(m1.group(1))
    m2 = re.search(r"(?:delta\s*g|δg|dg|energy|score)\s*(?:is|=|of)?\s*([-+]?\d+(?:\.\d+)?)", question, flags=re.IGNORECASE)
    if m2:
        return float(m2.group(1))
    # Fallback: standalone negative float in Ki query (e.g. "calculate Ki for -10.59")
    m3 = re.search(r"(-\d+(?:\.\d+)?)", question)
    if m3 and not re.search(r"-\d+(?:\.\d+)?\s*k\b", question, flags=re.IGNORECASE):
        return float(m3.group(1))
    return None


def _extract_concentration(question: str) -> Tuple[Optional[float], Optional[str]]:
    m = re.search(r"([-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?)\s*(nm|um|µm|μm|mm|pm|m)\b", question, flags=re.IGNORECASE)
    if m:
        return float(m.group(1)), m.group(2)
    return None, None


def _extract_conversion_params(question: str) -> Tuple[Optional[float], Optional[str], Optional[str]]:
    m = re.search(
        r"([-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?)\s*(nm|um|µm|μm|mm|pm|m)\b(?:\s*(?:to|into|in)\s*(nm|um|µm|μm|mm|pm|m)\b)?",
        question,
        flags=re.IGNORECASE,
    )
    if m:
        return float(m.group(1)), m.group(2), m.group(3)
    return None, None, None


def _extract_nodes_and_edges(question: str) -> Tuple[Optional[int], Optional[int]]:
    n_m = re.search(r"(?:(-?\d+)\s*nodes?\b|\bN\s*=\s*(-?\d+))", question, flags=re.IGNORECASE)
    e_m = re.search(r"(?:(-?\d+)\s*edges?\b|\bE\s*=\s*(-?\d+))", question, flags=re.IGNORECASE)
    n_val = int(n_m.group(1) or n_m.group(2)) if n_m else None
    e_val = int(e_m.group(1) or e_m.group(2)) if e_m else None
    return n_val, e_val


def _extract_hypergeometric_params(question: str) -> Optional[Tuple[Optional[int], Optional[int], Optional[int], Optional[int]]]:
    n_big = re.search(r"\bN\s*=\s*(-?\d+)", question)
    k_big = re.search(r"\bK\s*=\s*(-?\d+)", question)
    n_small = re.search(r"\bn\s*=\s*(-?\d+)", question)
    k_small = re.search(r"\bk\s*=\s*(-?\d+)", question)
    if any((n_big, k_big, n_small, k_small)):
        return (
            int(n_big.group(1)) if n_big else None,
            int(k_big.group(1)) if k_big else None,
            int(n_small.group(1)) if n_small else None,
            int(k_small.group(1)) if k_small else None,
        )
    return None


def _extract_p_values_list(question: str) -> Optional[List[float]]:
    nums = [float(x) for x in re.findall(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", question)]
    # Require >= 2 numbers for p-value correction list so e.g. a question number doesn't accidentally fire
    if len(nums) >= 2:
        return nums
    return None


def _extract_degree_and_nodes(question: str) -> Tuple[Optional[int], Optional[int]]:
    d_m = re.search(r"(?:degree\s*(?:is|=|of)?\s*(-?\d+)|(-?\d+)\s*neighbors?\b|k_?v\s*=\s*(-?\d+))", question, flags=re.IGNORECASE)
    n_m = re.search(r"(?:(-?\d+)\s*nodes?\b|\bN\s*=\s*(-?\d+))", question, flags=re.IGNORECASE)
    deg = int(d_m.group(1) or d_m.group(2) or d_m.group(3)) if d_m else None
    nodes = int(n_m.group(1) or n_m.group(2)) if n_m else None
    return deg, nodes


def _extract_closeness_params(question: str) -> Tuple[Optional[int], Optional[float]]:
    n_m = re.search(r"(?:(-?\d+)\s*nodes?\b|\bN\s*=\s*(-?\d+))", question, flags=re.IGNORECASE)
    d_m = re.search(r"(?:distance\s*sum\s*(?:is|=|of)?\s*(-?\d+(?:\.\d+)?)|sum\s*=\s*(-?\d+(?:\.\d+)?))", question, flags=re.IGNORECASE)
    nodes = int(n_m.group(1) or n_m.group(2)) if n_m else None
    dist = float(d_m.group(1) or d_m.group(2)) if d_m else None
    return nodes, dist


def _extract_clustering_params(question: str) -> Tuple[Optional[int], Optional[int]]:
    k_m = re.search(r"(?:degree\s*(?:is|=|of)?\s*(-?\d+)|k_?i?\s*=\s*(-?\d+))", question, flags=re.IGNORECASE)
    e_m = re.search(r"(?:(-?\d+)\s*(?:neighbor\s*)?edges?\b|e_?i?\s*=\s*(-?\d+))", question, flags=re.IGNORECASE)
    k_val = int(k_m.group(1) or k_m.group(2)) if k_m else None
    e_val = int(e_m.group(1) or e_m.group(2)) if e_m else None
    return k_val, e_val


def _extract_number_list(question: str) -> Optional[List[float]]:
    nums = [float(x) for x in re.findall(r"[-+]?\d+(?:\.\d+)?", question)]
    return nums if nums else None


def _extract_probability_params(question: str) -> Tuple[Optional[float], Optional[float]]:
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:out of|/|in)\s*(\d+(?:\.\d+)?)", question, flags=re.IGNORECASE)
    if m:
        return float(m.group(1)), float(m.group(2))
    return None, None


def _find_single_compound_and_gene(db: Session, question: str) -> Tuple[Optional[str], Optional[str]]:
    q_lower = question.lower()
    q_upper = question.upper()
    comp_name = None
    gene_sym = None
    for c in db.query(Compound).all():
        if re.search(rf"\b{re.escape(c.name.lower())}\b", q_lower):
            comp_name = c.name
            break
    for p in db.query(Protein).all():
        if re.search(rf"\b{re.escape(p.gene_symbol.upper())}\b", q_upper):
            gene_sym = p.gene_symbol
            break
    return comp_name, gene_sym


def _resolve_number_provenance(
    db: Session,
    question: str,
    history: List[Dict[str, str]],
    spec: FormulaSpec,
) -> Tuple[List[str], List[str]]:
    """Trace numbers mentioned in question or recent history back to DiscDockNet DB or constants."""
    text_pool = question + " " + " ".join(t.get("content", "") for t in history[-4:])
    notes: List[str] = []
    sources: List[str] = []

    nums = re.findall(r"[-+]?\d+(?:\.\d+)?", text_pool)
    neg_floats = []
    for n in nums:
        v = float(n)
        if v < 0 and "." in n:
            neg_floats.append(v)

    if neg_floats:
        target_val = neg_floats[0]
        hits = (
            db.query(DockingResult)
            .filter(DockingResult.binding_energy.between(target_val - 0.02, target_val + 0.02))
            .all()
        )
        if hits:
            desc = ", ".join(f"{h.compound_name}–{h.target_gene} (PDB {h.pdb_id or '-'})" for h in hits[:3])
            notes.append(f"{target_val:.2f} kcal/mol comes from DiscDockNet's `docking_results` table ({hits[0].docking_software}: {desc}).")
            sources.append("DockingResult")

    if spec.formula_id in {"inhibition_constant_ki", "binding_energy_delta_g"}:
        notes.append("R = 0.001987 kcal/(mol·K) is the universal gas constant, and T = 298.15 K (25 °C) is standard room temperature.")
        notes.append("Any Ki computed from ΔG = RT ln(Ki) or Ki = exp(ΔG / RT) is mathematically derived from that docking energy—it is NOT an experimental lab measurement.")

    if "69" in nums or "14" in nums or spec.formula_id == "network_density":
        edge_cnt = db.query(ProteinInteraction).count()
        prot_cnt = db.query(Protein).count()
        if edge_cnt or prot_cnt:
            notes.append(f"In DiscDockNet, `proteins` contains {prot_cnt} target genes and `protein_interactions` contains {edge_cnt} imported STRING edges.")
            sources.append("ProteinInteraction")

    if not notes:
        notes.append(f"Constants in `{spec.equation}` come from mathematical/thermodynamic definitions, while any biological inputs must come from DiscDockNet database records or user inputs.")

    return notes, sources


def format_formula_tutor_answer(analysis: FormulaAnalysis) -> str:
    """Render all 9 scientific formula elements in a patient, conversational tutor voice."""
    spec = analysis.formula
    calc = analysis.calculation
    mode = analysis.followup_mode

    if mode == "why_used":
        return (
            f"### Why We Use `{spec.equation}` ({spec.title})\n\n"
            f"{spec.why_used}\n\n"
            f"**Simple intuition:** {spec.simple_analogy}\n\n"
            f"**Connection to DiscDockNet:** {spec.discdocknet_context}\n\n"
            f"**Important caveat:** {spec.assumptions_and_limitations[0]}"
        )

    if mode == "simpler":
        return (
            f"### Plain-English Explanation of {spec.title}\n\n"
            f"At its heart, `{spec.equation}` calculates {spec.what_it_calculates[0].lower() + spec.what_it_calculates[1:]}\n\n"
            f"**Everyday analogy:** {spec.simple_analogy}\n\n"
            f"**What to watch out for:** {spec.assumptions_and_limitations[0]}"
        )

    if mode == "provenance":
        bullets = "\n".join(f"- {note}" for note in analysis.provenance_notes)
        return (
            f"### Where Those Numbers Come From\n\n"
            f"{bullets}\n\n"
            f"**Formula reminder:** `{spec.equation}` — {spec.assumptions_and_limitations[0]}"
        )

    if calc and calc.status == "missing_input":
        return (
            f"To run **{spec.title}** (`{spec.equation}`), I still need: **{', '.join(calc.missing_inputs)}**.\n\n"
            f"{calc.error_message}\n\n"
            f"*Tip:* If you'd like to see how the math works first, ask me to **\"Show an example of {spec.title.split('(')[0].strip()}\"**."
        )

    if calc and calc.status == "invalid_input":
        return (
            f"I can't run **{spec.title}** (`{spec.equation}`) with those values because of an input validity constraint:\n\n"
            f"- **Issue:** {calc.error_message}\n\n"
            f"Double-check your inputs and units, and I will recalculate it step by step right away."
        )

    parts: List[str] = []

    if calc and calc.status == "ok":
        prefix = (
            "**Worked Illustrative Example** *(teaching demonstration, not a fabricated dataset result)*:\n\n"
            if calc.is_illustrative_example
            else ""
        )
        parts.append(
            f"{prefix}**Final Result:** **{calc.final_result}**"
            + (f"\n\n*{calc.inputs['source_note']}*" if calc.inputs.get("source_note") else "")
        )

    parts.append(
        f"### 1. What It Calculates & Original Equation\n"
        f"{spec.what_it_calculates}\n\n"
        f"**Equation:** `{spec.equation}`"
    )

    var_lines = "\n".join(
        f"- **{v.symbol}** (*{v.name}*, units: `{v.units}`): {v.meaning}"
        for v in spec.variables
    )
    parts.append(
        f"### 2. Variables, Units & Why It Is Used\n"
        f"{var_lines}\n\n"
        f"**Why researchers use it:** {spec.why_used} {spec.simple_analogy}"
    )

    if calc and calc.status == "ok":
        step_lines = "\n".join(
            f"{idx}. **{st.description}:** `{st.expression}`"
            for idx, st in enumerate(calc.steps, start=1)
        )
        parts.append(
            f"### 3. Step-by-Step Substitution & Result\n"
            f"{step_lines}\n\n"
            f"**Plain-English meaning:** {calc.interpretation}"
        )

    lim_lines = "\n".join(f"- {item}" for item in spec.assumptions_and_limitations)
    parts.append(
        f"### 4. Assumptions, Limitations & DiscDockNet Context\n"
        f"{lim_lines}\n\n"
        f"**How DiscDockNet handles this:** {spec.discdocknet_context}"
    )

    return "\n\n".join(parts)
