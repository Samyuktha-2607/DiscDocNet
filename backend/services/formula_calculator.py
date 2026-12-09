"""Reliable Python numerical calculation engine for DiscDockNet Research Assistant."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
import statistics
from typing import Any, Dict, List, Optional

# Gas constant in kcal / (mol * K) = 8.31446261815324 / 4184.0
R_KCAL_PER_MOL_K = 0.00198720425864083
STANDARD_TEMP_K = 298.15

CONCENTRATION_FACTORS_TO_MOLAR: Dict[str, float] = {
    "M": 1.0,
    "MM": 1e-3,
    "UM": 1e-6,
    "µM": 1e-6,
    "ΜM": 1e-6,
    "NM": 1e-9,
    "PM": 1e-12,
}

CANONICAL_UNIT_LABELS: Dict[str, str] = {
    "M": "M",
    "MM": "mM",
    "UM": "µM",
    "µM": "µM",
    "ΜM": "µM",
    "NM": "nM",
    "PM": "pM",
}


@dataclass
class CalculationStep:
    description: str
    expression: str


@dataclass
class CalculationResult:
    formula_id: str
    status: str  # "ok", "missing_input", "invalid_input"
    equation: str
    inputs: Dict[str, Any] = field(default_factory=dict)
    steps: List[CalculationStep] = field(default_factory=list)
    final_result: str = ""
    unit_conversions: Dict[str, str] = field(default_factory=dict)
    structured_values: Dict[str, Any] = field(default_factory=dict)
    interpretation: str = ""
    missing_inputs: List[str] = field(default_factory=list)
    error_message: str = ""
    is_illustrative_example: bool = False


def normalize_unit(unit: str) -> Optional[str]:
    clean = (unit or "").strip()
    if not clean:
        return None
    upper = clean.replace("μ", "µ").upper()
    if upper in CONCENTRATION_FACTORS_TO_MOLAR:
        return CANONICAL_UNIT_LABELS[upper]
    return None


def format_concentration_scales(molar_value: float) -> Dict[str, str]:
    """Return formatted M, mM, µM, and nM strings from a Molar value."""
    return {
        "M": f"{molar_value:.4e} M",
        "mM": f"{molar_value * 1e3:.4g} mM",
        "µM": f"{molar_value * 1e6:.4g} µM",
        "nM": f"{molar_value * 1e9:.4g} nM",
    }


def calculate_ki_from_delta_g(
    delta_g_kcal_mol: Optional[float],
    temperature_k: float = STANDARD_TEMP_K,
    source_note: str = "",
) -> CalculationResult:
    """Compute estimated Ki = exp(ΔG / (R * T)) with full steps and unit conversions."""
    if delta_g_kcal_mol is None:
        return CalculationResult(
            formula_id="inhibition_constant_ki",
            status="missing_input",
            equation="Ki = exp(ΔG / (R · T))",
            missing_inputs=["ΔG (binding free energy in kcal/mol)"],
            error_message=(
                "To calculate an estimated Ki, please provide a docking binding free energy ΔG in kcal/mol, "
                "or name a specific DiscDockNet compound–target pair."
            ),
        )

    if not math.isfinite(delta_g_kcal_mol) or not math.isfinite(temperature_k) or temperature_k <= 0:
        return CalculationResult(
            formula_id="inhibition_constant_ki",
            status="invalid_input",
            equation="Ki = exp(ΔG / (R · T))",
            inputs={"delta_g_kcal_mol": delta_g_kcal_mol, "temperature_k": temperature_k},
            error_message=(
                "Invalid thermodynamic input: temperature T must be strictly greater than 0 K, "
                "and ΔG must be a finite number in kcal/mol."
            ),
        )

    rt = R_KCAL_PER_MOL_K * temperature_k
    exponent = delta_g_kcal_mol / rt
    if exponent > 700:
        return CalculationResult(
            formula_id="inhibition_constant_ki",
            status="invalid_input",
            equation="Ki = exp(ΔG / (R · T))",
            inputs={"delta_g_kcal_mol": delta_g_kcal_mol, "temperature_k": temperature_k},
            error_message="ΔG is too large positively for floating-point exponential Ki evaluation.",
        )

    ki_molar = math.exp(exponent)
    scales = format_concentration_scales(ki_molar)
    ki_nm = ki_molar * 1e9
    ki_um = ki_molar * 1e6

    if ki_molar > 1.0:
        interp = (
            f"A positive ΔG ({delta_g_kcal_mol:+.2f} kcal/mol) corresponds to thermodynamically unfavorable "
            f"binding (estimated Ki > 1 M: {scales['M']})."
        )
    elif ki_nm < 1000.0:
        interp = (
            f"A ΔG of {delta_g_kcal_mol:.2f} kcal/mol translates to a theoretical estimate of {ki_nm:.2f} nM "
            f"({ki_um:.4g} µM). In computational screening, sub-micromolar estimates look promising on paper, "
            "but remember this is purely an in silico estimate—never an experimentally measured Ki."
        )
    else:
        interp = (
            f"A ΔG of {delta_g_kcal_mol:.2f} kcal/mol translates to an estimated Ki of {ki_um:.4g} µM "
            f"({scales['nM']}), representing moderate predicted binding affinity under ideal assumptions."
        )

    steps = [
        CalculationStep(
            "Compute thermal energy RT at T = %.2f K" % temperature_k,
            f"RT = {R_KCAL_PER_MOL_K:.9f} × {temperature_k:.2f} = {rt:.6f} kcal/mol",
        ),
        CalculationStep(
            "Divide ΔG by RT",
            f"ΔG / (RT) = {delta_g_kcal_mol:.4g} / {rt:.6f} = {exponent:.4f}",
        ),
        CalculationStep(
            "Exponentiate to get Ki in Molar (M)",
            f"Ki = exp({exponent:.4f}) = {ki_molar:.4e} M",
        ),
        CalculationStep(
            "Convert Molar to millimolar (mM), micromolar (µM), and nanomolar (nM)",
            f"{scales['M']} = {scales['mM']} = {scales['µM']} = {scales['nM']}",
        ),
    ]

    return CalculationResult(
        formula_id="inhibition_constant_ki",
        status="ok",
        equation="Ki = exp(ΔG / (R · T))",
        inputs={
            "delta_g_kcal_mol": delta_g_kcal_mol,
            "temperature_k": temperature_k,
            "source_note": source_note,
        },
        steps=steps,
        final_result=f"{scales['nM']} ({scales['µM']}, {scales['M']})",
        unit_conversions=scales,
        structured_values={
            "ki_M": ki_molar,
            "ki_mM": ki_molar * 1e3,
            "ki_uM": ki_um,
            "ki_nM": ki_nm,
            "rt": rt,
            "exponent": exponent,
        },
        interpretation=interp,
    )


def calculate_delta_g_from_ki(
    ki_value: Optional[float],
    unit: str = "nM",
    temperature_k: float = STANDARD_TEMP_K,
) -> CalculationResult:
    """Compute ΔG = R * T * ln(Ki) after normalizing Ki to Molar."""
    if ki_value is None:
        return CalculationResult(
            formula_id="binding_energy_delta_g",
            status="missing_input",
            equation="ΔG = R · T · ln(Ki)",
            missing_inputs=["Ki concentration value and unit (e.g., 17.3 nM or 1.4 µM)"],
            error_message="Please provide a positive Ki concentration and unit (M, mM, µM, or nM) to calculate ΔG.",
        )

    norm_u = normalize_unit(unit)
    if norm_u is None:
        return CalculationResult(
            formula_id="binding_energy_delta_g",
            status="invalid_input",
            equation="ΔG = R · T · ln(Ki)",
            error_message=f"Unsupported concentration unit '{unit}'. Supported units: M, mM, µM (uM), nM, pM.",
        )

    if not math.isfinite(ki_value) or ki_value <= 0 or not math.isfinite(temperature_k) or temperature_k <= 0:
        return CalculationResult(
            formula_id="binding_energy_delta_g",
            status="invalid_input",
            equation="ΔG = R · T · ln(Ki)",
            error_message="Ki must be strictly greater than 0 (since ln(Ki) is undefined at 0 or negative values) and T > 0 K.",
        )

    factor = CONCENTRATION_FACTORS_TO_MOLAR[norm_u.upper()]
    ki_molar = ki_value * factor
    rt = R_KCAL_PER_MOL_K * temperature_k
    ln_ki = math.log(ki_molar)
    delta_g = rt * ln_ki

    steps = [
        CalculationStep(
            f"Convert Ki from {norm_u} to Molar (M)",
            f"Ki = {ki_value:g} {norm_u} × {factor:.0e} = {ki_molar:.4e} M",
        ),
        CalculationStep(
            "Take the natural logarithm ln(Ki)",
            f"ln({ki_molar:.4e}) = {ln_ki:.4f}",
        ),
        CalculationStep(
            f"Multiply by RT = {rt:.6f} kcal/mol at {temperature_k:.2f} K",
            f"ΔG = {rt:.6f} × ({ln_ki:.4f}) = {delta_g:.2f} kcal/mol",
        ),
    ]

    return CalculationResult(
        formula_id="binding_energy_delta_g",
        status="ok",
        equation="ΔG = R · T · ln(Ki)",
        inputs={"ki_value": ki_value, "unit": norm_u, "temperature_k": temperature_k},
        steps=steps,
        final_result=f"{delta_g:.2f} kcal/mol",
        unit_conversions=format_concentration_scales(ki_molar),
        structured_values={"delta_g_kcal_mol": delta_g, "ki_M": ki_molar, "ln_ki": ln_ki, "rt": rt},
        interpretation=(
            f"An equilibrium constant of {ki_value:g} {norm_u} corresponds to a standard binding free energy of "
            f"{delta_g:.2f} kcal/mol at {temperature_k:.2f} K."
        ),
    )


def convert_concentration_units(
    value: Optional[float],
    from_unit: Optional[str],
    to_unit: Optional[str] = None,
) -> CalculationResult:
    """Convert biochemical concentrations accurately across M, mM, µM, and nM."""
    if value is None or not from_unit:
        return CalculationResult(
            formula_id="concentration_unit_conversion",
            status="missing_input",
            equation="1 M = 10³ mM = 10⁶ µM = 10⁹ nM",
            missing_inputs=["value and source unit (e.g., 8460 nM or 1.4 µM)"],
            error_message="Please specify a numerical concentration and unit (M, mM, µM, or nM) to convert.",
        )

    norm_from = normalize_unit(from_unit)
    norm_to = normalize_unit(to_unit) if to_unit else None
    if norm_from is None or (to_unit and norm_to is None):
        return CalculationResult(
            formula_id="concentration_unit_conversion",
            status="invalid_input",
            equation="1 M = 10³ mM = 10⁶ µM = 10⁹ nM",
            error_message="Unsupported unit. Please use M, mM, µM (or uM), nM, or pM.",
        )

    if not math.isfinite(value) or value < 0:
        return CalculationResult(
            formula_id="concentration_unit_conversion",
            status="invalid_input",
            equation="1 M = 10³ mM = 10⁶ µM = 10⁹ nM",
            error_message="Concentration values cannot be negative or non-finite.",
        )

    factor_from = CONCENTRATION_FACTORS_TO_MOLAR[norm_from.upper()]
    molar = value * factor_from
    scales = format_concentration_scales(molar)
    steps = [
        CalculationStep(
            f"Convert {value:g} {norm_from} to Molar (M)",
            f"{value:g} × {factor_from:.0e} = {scales['M']}",
        ),
        CalculationStep(
            "Scale across standard concentration units",
            f"{scales['M']} | {scales['mM']} | {scales['µM']} | {scales['nM']}",
        ),
    ]
    final_str = scales[norm_to] if norm_to and norm_to in scales else f"{scales['M']} = {scales['mM']} = {scales['µM']} = {scales['nM']}"

    return CalculationResult(
        formula_id="concentration_unit_conversion",
        status="ok",
        equation="1 M = 10³ mM = 10⁶ µM = 10⁹ nM",
        inputs={"value": value, "from_unit": norm_from, "to_unit": norm_to},
        steps=steps,
        final_result=final_str,
        unit_conversions=scales,
        structured_values={"molar": molar, "mM": molar * 1e3, "uM": molar * 1e6, "nM": molar * 1e9},
        interpretation=f"{value:g} {norm_from} is identically equal to {scales['µM']} ({scales['nM']}).",
    )


def calculate_hypergeometric_ora(
    N: Optional[int],
    K: Optional[int],
    n: Optional[int],
    k: Optional[int],
    is_example: bool = False,
) -> CalculationResult:
    """Exact hypergeometric probability P(X=k) and ORA right-tail p-value P(X >= k)."""
    if any(v is None for v in (N, K, n, k)):
        return CalculationResult(
            formula_id="hypergeometric_ora",
            status="missing_input",
            equation="p = Σ_{i=k}^{min(n,K)} C(K, i) · C(N − K, n − i) / C(N, n)",
            missing_inputs=["N (background genes), K (pathway size), n (study list size), k (overlap count)"],
            error_message="To run an exact hypergeometric ORA calculation, please provide N, K, n, and k.",
        )

    assert N is not None and K is not None and n is not None and k is not None
    if N < 1 or K < 0 or n < 0 or K > N or n > N:
        return CalculationResult(
            formula_id="hypergeometric_ora",
            status="invalid_input",
            equation="p = Σ_{i=k}^{min(n,K)} C(K, i) · C(N − K, n − i) / C(N, n)",
            error_message=f"Invalid counts: require N ≥ 1 and 0 ≤ K, n ≤ N (received N={N}, K={K}, n={n}, k={k}).",
        )

    min_valid_k = max(0, n + K - N)
    max_valid_k = min(n, K)
    if k < min_valid_k or k > max_valid_k:
        return CalculationResult(
            formula_id="hypergeometric_ora",
            status="invalid_input",
            equation="p = Σ_{i=k}^{min(n,K)} C(K, i) · C(N − K, n − i) / C(N, n)",
            error_message=f"Overlap count k={k} must satisfy {min_valid_k} ≤ k ≤ min(n, K) = {max_valid_k}.",
        )

    total_ways = math.comb(N, n)
    exact_ways = math.comb(K, k) * math.comb(N - K, n - k)
    exact_prob = exact_ways / total_ways
    ora_p_value = sum(
        (math.comb(K, i) * math.comb(N - K, n - i)) / total_ways
        for i in range(k, max_valid_k + 1)
    )
    ora_p_value = min(1.0, ora_p_value)
    expected = (n * K) / N
    fold_enrichment = (k / expected) if expected > 0 else None

    steps = [
        CalculationStep(
            "Count total ways to choose n genes from background N",
            f"C({N}, {n}) = {total_ways:,}" if total_ways < 10**12 else f"C({N}, {n}) = {total_ways:.4e}",
        ),
        CalculationStep(
            f"Compute exact point probability P(X = {k})",
            f"C({K}, {k}) × C({N - K}, {n - k}) / C({N}, {n}) = {exact_prob:.4e}",
        ),
        CalculationStep(
            f"Sum upper-tail outcomes from i = {k} to min({n}, {K}) = {max_valid_k} for ORA p-value",
            f"p = Σ P(X = i) = {ora_p_value:.4e}",
        ),
        CalculationStep(
            "Compare observed overlap k against random expectation E[X] = (n · K) / N",
            f"Expected = ({n} × {K}) / {N} = {expected:.2f} genes"
            + (f" → Fold enrichment = {k} / {expected:.2f} = {fold_enrichment:.2f}x" if fold_enrichment else ""),
        ),
    ]

    return CalculationResult(
        formula_id="hypergeometric_ora",
        status="ok",
        equation="p = Σ_{i=k}^{min(n,K)} [ C(K, i) · C(N − K, n − i) ] / C(N, n)",
        inputs={"N": N, "K": K, "n": n, "k": k},
        steps=steps,
        final_result=f"ORA p-value = {ora_p_value:.4e} (exact P(X={k}) = {exact_prob:.4e})",
        structured_values={
            "ora_p_value": ora_p_value,
            "exact_probability": exact_prob,
            "expected_overlap": expected,
            "fold_enrichment": fold_enrichment,
        },
        interpretation=(
            f"Seeing {k} pathway genes out of {n} tested (when random chance expects ~{expected:.2f}) has an "
            f"over-representation p-value of {ora_p_value:.4e}. Even if statistically significant, remember enrichment "
            "reflects gene-set overlap—not experimental proof that the pathway is activated."
        ),
        is_illustrative_example=is_example,
    )


def calculate_benjamini_hochberg(
    p_values: Optional[List[float]],
    alpha: float = 0.05,
    is_example: bool = False,
) -> CalculationResult:
    """Compute Benjamini–Hochberg step-up adjusted FDR q-values with monotonicity enforced."""
    if not p_values:
        return CalculationResult(
            formula_id="benjamini_hochberg_fdr",
            status="missing_input",
            equation="FDR_(i) = min_{j ≥ i}[ min(1, m · p_(j) / j) ]",
            missing_inputs=["list of raw p-values between 0 and 1 (e.g., 0.001, 0.015, 0.04, 0.25)"],
            error_message="Please provide a list of raw p-values (0 to 1) to run Benjamini–Hochberg correction.",
        )

    if any((not math.isfinite(p)) or p < 0 or p > 1 for p in p_values) or not (0 < alpha < 1):
        return CalculationResult(
            formula_id="benjamini_hochberg_fdr",
            status="invalid_input",
            equation="FDR_(i) = min_{j ≥ i}[ min(1, m · p_(j) / j) ]",
            error_message="All p-values must be between 0 and 1, and significance threshold alpha must be strictly between 0 and 1.",
        )

    m = len(p_values)
    indexed = sorted(enumerate(p_values), key=lambda item: item[1])
    raw_bh = [min(1.0, (m * p) / rank) for rank, (_, p) in enumerate(indexed, start=1)]

    # Enforce monotonic non-decreasing adjusted values from largest rank back down to 1
    adjusted_sorted = [0.0] * m
    running_min = 1.0
    for idx in range(m - 1, -1, -1):
        running_min = min(running_min, raw_bh[idx])
        adjusted_sorted[idx] = running_min

    rows = []
    for rank, ((orig_idx, p), raw_val, fdr_val) in enumerate(zip(indexed, raw_bh, adjusted_sorted), start=1):
        threshold = (rank / m) * alpha
        rows.append(
            {
                "rank": rank,
                "original_index": orig_idx + 1,
                "p_value": p,
                "bh_threshold": threshold,
                "raw_bh": raw_val,
                "fdr": fdr_val,
                "significant": fdr_val <= alpha,
            }
        )

    sig_count = sum(1 for r in rows if r["significant"])
    row_lines = "; ".join(
        f"Rank {r['rank']}: p={r['p_value']:g} → m·p/i={r['raw_bh']:.4g} → FDR={r['fdr']:.4g} ({'sig' if r['significant'] else 'ns'})"
        for r in rows[:6]
    )
    steps = [
        CalculationStep(f"Sort m = {m} raw p-values from smallest to largest", ", ".join(f"{r['p_value']:g}" for r in rows)),
        CalculationStep("Compute m · p_(i) / i and apply reverse cumulative minimum", row_lines),
    ]

    return CalculationResult(
        formula_id="benjamini_hochberg_fdr",
        status="ok",
        equation="FDR_(i) = min_{j ≥ i}[ min(1, m · p_(j) / j) ]",
        inputs={"p_values": p_values, "m": m, "alpha": alpha},
        steps=steps,
        final_result=f"{sig_count} of {m} tests remain significant at FDR ≤ {alpha:g} (FDR values: {', '.join(f'{r['fdr']:.4g}' for r in rows)})",
        structured_values={"rows": rows, "significant_count": sig_count, "m": m},
        interpretation=(
            f"After accounting for testing {m} hypotheses simultaneously, {sig_count} pass the FDR ≤ {alpha:g} cutoff. "
            "Notice how a test with raw p = 0.04 might fail FDR correction once multiplied by m/i."
        ),
        is_illustrative_example=is_example,
    )


def calculate_network_density(
    num_nodes: Optional[int],
    num_edges: Optional[int],
    source_note: str = "",
) -> CalculationResult:
    """Compute undirected network density D = 2E / (N * (N - 1))."""
    if num_nodes is None or num_edges is None:
        return CalculationResult(
            formula_id="network_density",
            status="missing_input",
            equation="D = (2 · E) / (N · (N − 1))",
            missing_inputs=["N (number of nodes) and E (number of edges)"],
            error_message="To calculate network density, please provide both the number of nodes (N) and edges (E).",
        )

    if num_nodes < 2 or num_edges < 0:
        return CalculationResult(
            formula_id="network_density",
            status="invalid_input",
            equation="D = (2 · E) / (N · (N − 1))",
            error_message="Network density requires N ≥ 2 nodes and non-negative edges E ≥ 0.",
        )

    max_edges = (num_nodes * (num_nodes - 1)) // 2
    if num_edges > max_edges:
        return CalculationResult(
            formula_id="network_density",
            status="invalid_input",
            equation="D = (2 · E) / (N · (N − 1))",
            error_message=f"An undirected simple graph with N={num_nodes} nodes can have at most {max_edges} edges (received E={num_edges}).",
        )

    density = (2.0 * num_edges) / (num_nodes * (num_nodes - 1))
    steps = [
        CalculationStep("Calculate maximum possible undirected edges", f"E_max = {num_nodes} × ({num_nodes} − 1) / 2 = {max_edges}"),
        CalculationStep("Divide observed edges by maximum edges", f"D = (2 × {num_edges}) / ({num_nodes} × {num_nodes - 1}) = {2 * num_edges} / {num_nodes * (num_nodes - 1)} = {density:.4f}"),
    ]

    return CalculationResult(
        formula_id="network_density",
        status="ok",
        equation="D = (2 · E) / (N · (N − 1))",
        inputs={"N": num_nodes, "E": num_edges, "source_note": source_note},
        steps=steps,
        final_result=f"D = {density:.4f} ({density * 100:.2f}% of maximum possible edges)",
        structured_values={"density": density, "percent": density * 100.0, "max_edges": max_edges},
        interpretation=(
            f"{num_edges} out of {max_edges} possible pairwise links are present ({density * 100:.1f}% density). "
            + ("That is a very dense, tightly coupled module." if density >= 0.5 else "That reflects a moderately connected or sparse network.")
        ),
    )


def calculate_degree_centrality(degree: Optional[int], num_nodes: Optional[int]) -> CalculationResult:
    if degree is None or num_nodes is None:
        return CalculationResult(
            formula_id="degree_centrality",
            status="missing_input",
            equation="C_D(v) = k_v / (N − 1)",
            missing_inputs=["node degree k_v and total node count N"],
            error_message="Please specify both the node degree k_v and total network node count N.",
        )
    if num_nodes < 2 or degree < 0 or degree > num_nodes - 1:
        return CalculationResult(
            formula_id="degree_centrality",
            status="invalid_input",
            equation="C_D(v) = k_v / (N − 1)",
            error_message=f"Require N ≥ 2 and 0 ≤ degree ≤ N − 1 (received k_v={degree}, N={num_nodes}).",
        )
    c_d = degree / (num_nodes - 1)
    steps = [
        CalculationStep("Determine maximum possible neighbors", f"N − 1 = {num_nodes} − 1 = {num_nodes - 1}"),
        CalculationStep("Divide node degree by N − 1", f"C_D = {degree} / {num_nodes - 1} = {c_d:.4f}"),
    ]
    return CalculationResult(
        formula_id="degree_centrality",
        status="ok",
        equation="C_D(v) = k_v / (N − 1)",
        inputs={"k_v": degree, "N": num_nodes},
        steps=steps,
        final_result=f"C_D = {c_d:.4f} ({c_d * 100:.1f}% of possible partners)",
        structured_values={"degree_centrality": c_d},
        interpretation=f"This protein connects directly to {degree} of the other {num_nodes - 1} proteins ({c_d * 100:.1f}%).",
    )


def calculate_closeness_centrality(
    num_nodes: Optional[int],
    distance_sum: Optional[float],
) -> CalculationResult:
    if num_nodes is None or distance_sum is None:
        return CalculationResult(
            formula_id="closeness_centrality",
            status="missing_input",
            equation="C_C(v) = (N − 1) / Σ d(v, u)",
            missing_inputs=["total nodes N and sum of shortest-path distances Σ d(v, u)"],
            error_message="Please provide total node count N and the sum of shortest-path distances Σ d(v, u).",
        )
    if num_nodes < 2 or not math.isfinite(distance_sum) or distance_sum < (num_nodes - 1):
        return CalculationResult(
            formula_id="closeness_centrality",
            status="invalid_input",
            equation="C_C(v) = (N − 1) / Σ d(v, u)",
            error_message=f"Require N ≥ 2 and Σ d(v, u) ≥ N − 1 (since every other reachable node is at least 1 hop away).",
        )
    c_c = (num_nodes - 1) / distance_sum
    avg_dist = distance_sum / (num_nodes - 1)
    steps = [
        CalculationStep("Divide (N − 1) by the sum of shortest-path distances", f"C_C = ({num_nodes} − 1) / {distance_sum:g} = {num_nodes - 1} / {distance_sum:g} = {c_c:.4f}"),
        CalculationStep("Compute average shortest-path hops", f"Average hops = {distance_sum:g} / {num_nodes - 1} = {avg_dist:.3f}"),
    ]
    return CalculationResult(
        formula_id="closeness_centrality",
        status="ok",
        equation="C_C(v) = (N − 1) / Σ d(v, u)",
        inputs={"N": num_nodes, "distance_sum": distance_sum},
        steps=steps,
        final_result=f"C_C = {c_c:.4f} (average distance = {avg_dist:.2f} hops)",
        structured_values={"closeness_centrality": c_c, "average_distance": avg_dist},
        interpretation=f"A closeness score of {c_c:.4f} means this node sits an average of {avg_dist:.2f} steps away from every other node.",
    )


def calculate_clustering_coefficient(
    degree_k: Optional[int],
    neighbor_edges: Optional[int],
) -> CalculationResult:
    if degree_k is None or neighbor_edges is None:
        return CalculationResult(
            formula_id="clustering_coefficient",
            status="missing_input",
            equation="C_i = (2 · e_i) / (k_i · (k_i − 1))",
            missing_inputs=["node degree k_i and number of edges among neighbors e_i"],
            error_message="Please specify both the node degree k_i and the number of connections among its neighbors e_i.",
        )
    if degree_k < 0 or neighbor_edges < 0:
        return CalculationResult(
            formula_id="clustering_coefficient",
            status="invalid_input",
            equation="C_i = (2 · e_i) / (k_i · (k_i − 1))",
            error_message="Degree k_i and neighbor edges e_i cannot be negative.",
        )
    if degree_k < 2:
        if neighbor_edges > 0:
            return CalculationResult(
                formula_id="clustering_coefficient",
                status="invalid_input",
                equation="C_i = (2 · e_i) / (k_i · (k_i − 1))",
                error_message=f"With degree k_i={degree_k}, there cannot be {neighbor_edges} edges between neighbors.",
            )
        return CalculationResult(
            formula_id="clustering_coefficient",
            status="ok",
            equation="C_i = (2 · e_i) / (k_i · (k_i − 1))",
            inputs={"k_i": degree_k, "e_i": 0},
            steps=[CalculationStep("Fewer than 2 neighbors", "By definition, C_i = 0 when k_i < 2.")],
            final_result="C_i = 0.0000",
            structured_values={"clustering_coefficient": 0.0},
            interpretation="Because this node has fewer than 2 neighbors, no triangles can form around it.",
        )

    max_neighbor_edges = (degree_k * (degree_k - 1)) // 2
    if neighbor_edges > max_neighbor_edges:
        return CalculationResult(
            formula_id="clustering_coefficient",
            status="invalid_input",
            equation="C_i = (2 · e_i) / (k_i · (k_i − 1))",
            error_message=f"Among k_i={degree_k} neighbors, at most {max_neighbor_edges} pairwise edges can exist (received e_i={neighbor_edges}).",
        )
    c_i = (2.0 * neighbor_edges) / (degree_k * (degree_k - 1))
    steps = [
        CalculationStep("Maximum possible neighbor–neighbor edges", f"{degree_k} × ({degree_k} − 1) / 2 = {max_neighbor_edges}"),
        CalculationStep("Divide observed neighbor edges by maximum", f"C_i = (2 × {neighbor_edges}) / ({degree_k} × {degree_k - 1}) = {c_i:.4f}"),
    ]
    return CalculationResult(
        formula_id="clustering_coefficient",
        status="ok",
        equation="C_i = (2 · e_i) / (k_i · (k_i − 1))",
        inputs={"k_i": degree_k, "e_i": neighbor_edges},
        steps=steps,
        final_result=f"C_i = {c_i:.4f} ({c_i * 100:.1f}%)",
        structured_values={"clustering_coefficient": c_i, "max_neighbor_edges": max_neighbor_edges},
        interpretation=f"{c_i * 100:.1f}% of this node's neighbors also interact directly with one another.",
    )


def calculate_summary_statistics(
    values: Optional[List[float]],
    mode: str = "sd",  # "mean" or "sd"
) -> CalculationResult:
    """Compute sample mean and sample/population standard deviation accurately."""
    formula_id = "sample_mean" if mode == "mean" else "standard_deviation"
    eq = "x̄ = (1 / n) · Σ x_i" if mode == "mean" else "s = √[ (1 / (n − 1)) · Σ (x_i − x̄)² ]"
    if not values:
        return CalculationResult(
            formula_id=formula_id,
            status="missing_input",
            equation=eq,
            missing_inputs=["a list of numeric measurements"],
            error_message="Please provide a list of numbers (for example: -10.59, -8.69, -8.45, -8.14, -7.59).",
        )
    if any(not math.isfinite(v) for v in values):
        return CalculationResult(
            formula_id=formula_id,
            status="invalid_input",
            equation=eq,
            error_message="All input values must be finite real numbers.",
        )

    n = len(values)
    total = sum(values)
    mean_val = total / n
    if mode == "mean":
        steps = [
            CalculationStep(f"Sum all n = {n} values", f"Σ x_i = {total:.4f}"),
            CalculationStep("Divide by n", f"x̄ = {total:.4f} / {n} = {mean_val:.4f}"),
        ]
        return CalculationResult(
            formula_id="sample_mean",
            status="ok",
            equation=eq,
            inputs={"values": values, "n": n},
            steps=steps,
            final_result=f"x̄ = {mean_val:.4f}",
            structured_values={"mean": mean_val, "n": n, "sum": total},
            interpretation=f"The average across the {n} provided measurements is {mean_val:.4f}.",
        )

    if n < 2:
        return CalculationResult(
            formula_id="standard_deviation",
            status="invalid_input",
            equation=eq,
            error_message="Sample standard deviation requires at least 2 measurements (so n − 1 ≥ 1).",
        )

    sq_devs = [(v - mean_val) ** 2 for v in values]
    sum_sq = sum(sq_devs)
    sample_var = sum_sq / (n - 1)
    sample_sd = math.sqrt(sample_var)
    pop_sd = statistics.pstdev(values)

    steps = [
        CalculationStep(f"Compute sample mean x̄ across n = {n} values", f"x̄ = {total:.4f} / {n} = {mean_val:.4f}"),
        CalculationStep("Sum squared deviations Σ(x_i − x̄)²", f"Σ(x_i − x̄)² = {sum_sq:.4f}"),
        CalculationStep("Divide by (n − 1) and take square root", f"s = √({sum_sq:.4f} / {n - 1}) = √({sample_var:.4f}) = {sample_sd:.4f}  (population σ = {pop_sd:.4f})"),
    ]
    return CalculationResult(
        formula_id="standard_deviation",
        status="ok",
        equation=eq,
        inputs={"values": values, "n": n},
        steps=steps,
        final_result=f"Sample SD (s) = {sample_sd:.4f}  (Mean x̄ = {mean_val:.4f}, Population σ = {pop_sd:.4f})",
        structured_values={"mean": mean_val, "sample_sd": sample_sd, "population_sd": pop_sd, "n": n},
        interpretation=f"Values cluster around {mean_val:.4f} with a typical spread (sample SD) of {sample_sd:.4f}.",
    )


def calculate_probability(
    favorable: Optional[float],
    total: Optional[float],
) -> CalculationResult:
    if favorable is None or total is None:
        return CalculationResult(
            formula_id="probability_basics",
            status="missing_input",
            equation="P(A) = favorable outcomes / total outcomes",
            missing_inputs=["favorable outcome count and total outcome count"],
            error_message="Please specify both the favorable count and total possible count to calculate probability.",
        )
    if not math.isfinite(favorable) or not math.isfinite(total) or total <= 0 or favorable < 0 or favorable > total:
        return CalculationResult(
            formula_id="probability_basics",
            status="invalid_input",
            equation="P(A) = favorable outcomes / total outcomes",
            error_message="Probability requires total > 0 and 0 ≤ favorable ≤ total.",
        )
    prob = favorable / total
    steps = [
        CalculationStep("Divide favorable count by total count", f"P(A) = {favorable:g} / {total:g} = {prob:.4f} ({prob * 100:.2f}%)"),
    ]
    return CalculationResult(
        formula_id="probability_basics",
        status="ok",
        equation="P(A) = favorable outcomes / total outcomes",
        inputs={"favorable": favorable, "total": total},
        steps=steps,
        final_result=f"P(A) = {prob:.4f} ({prob * 100:.2f}%)",
        structured_values={"probability": prob, "percent": prob * 100.0},
        interpretation=f"Event A occurs with probability {prob:.4f} ({prob * 100:.2f}%).",
    )
