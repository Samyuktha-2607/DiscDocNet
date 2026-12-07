"""Authoritative catalog of scientific formulas and teaching metadata for DiscDockNet."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class FormulaVariable:
    symbol: str
    name: str
    units: str
    meaning: str


@dataclass(frozen=True)
class FormulaSpec:
    formula_id: str
    title: str
    category: str  # "docking", "enrichment", "ppi_network", "statistics"
    what_it_calculates: str
    equation: str
    variables: List[FormulaVariable]
    why_used: str
    simple_analogy: str
    assumptions_and_limitations: List[str]
    discdocknet_context: str
    keywords: List[str] = field(default_factory=list)


FORMULA_CATALOG: Dict[str, FormulaSpec] = {
    "inhibition_constant_ki": FormulaSpec(
        formula_id="inhibition_constant_ki",
        title="Estimated Inhibition / Dissociation Constant from Docking Energy (Ki)",
        category="docking",
        what_it_calculates=(
            "Converts a predicted Gibbs free energy of binding (ΔG) into an estimated inhibition "
            "or dissociation constant (Ki), showing roughly what ligand concentration corresponds to "
            "that binding energy under standard thermodynamic equilibrium assumptions."
        ),
        equation="Ki = exp(ΔG / (R · T))",
        variables=[
            FormulaVariable("Ki", "Inhibition / dissociation constant", "M (converted to mM, µM, nM)", "Concentration tied to half-maximal target occupancy at equilibrium; smaller Ki means tighter predicted binding."),
            FormulaVariable("ΔG", "Binding free energy", "kcal/mol", "Negative values indicate energetically favorable ligand–protein binding."),
            FormulaVariable("R", "Universal gas constant", "kcal/(mol·K)", "0.00198720425864083 kcal/(mol·K)."),
            FormulaVariable("T", "Absolute temperature", "K (Kelvin)", "Standard temperature is 298.15 K (25 °C); RT ≈ 0.592485 kcal/mol."),
        ],
        why_used=(
            "Researchers often find concentrations (like nM or µM) much more intuitive than kcal/mol "
            "because wet-lab assays report IC50, Ki, or Kd in concentration units."
        ),
        simple_analogy=(
            "Think of ΔG as how deep a valley holds a ball, and Ki as how strongly the ball resists shaking loose. "
            "Because the relationship is exponential, even a small improvement of ~1.36 kcal/mol changes estimated Ki by about 10-fold!"
        ),
        assumptions_and_limitations=[
            "A docking-derived Ki is strictly a computational estimate—NEVER an experimentally measured Ki or IC50.",
            "Assumes ideal thermodynamic equilibrium at fixed temperature (typically 298.15 K), standard state 1 M reference concentration, and rigid or semi-flexible receptor geometry.",
            "AutoDock 4.2.6 scores use empirical/semi-empirical approximations and typically carry ~2–3 kcal/mol uncertainty (which can shift estimated Ki by 10x–100x).",
            "Does not account for solvent dynamics, protein conformational rearrangement, pharmacokinetics, or competing cellular molecules.",
        ],
        discdocknet_context=(
            "DiscDockNet stores AutoDock 4.2.6 binding_energy values (kcal/mol) in docking_results, while keeping "
            "experimentally curated ChEMBL IC50/EC50 records strictly separate in compound_targets."
        ),
        keywords=["calculate ki", "find ki", "estimate ki", "ki from", "exp(δg", "exp(dg", "ki = exp", "what is ki"],
    ),
    "binding_energy_delta_g": FormulaSpec(
        formula_id="binding_energy_delta_g",
        title="Gibbs Binding Free Energy from Inhibition Constant (ΔG)",
        category="docking",
        what_it_calculates=(
            "Converts an equilibrium binding or inhibition constant (Ki) in Molar concentration into "
            "Gibbs free energy of binding (ΔG) in kcal/mol."
        ),
        equation="ΔG = R · T · ln(Ki)",
        variables=[
            FormulaVariable("ΔG", "Gibbs free energy of binding", "kcal/mol", "Energy change upon forming the ligand–protein complex."),
            FormulaVariable("R", "Universal gas constant", "kcal/(mol·K)", "0.00198720425864083 kcal/(mol·K)."),
            FormulaVariable("T", "Absolute temperature", "K (Kelvin)", "Typically 298.15 K (25 °C) in standard biochemical thermodynamics."),
            FormulaVariable("Ki", "Equilibrium constant", "M (mol/L)", "Must be converted to Molar (M) before taking the natural logarithm ln(Ki)."),
        ],
        why_used=(
            "Allows comparing experimental affinity constants (such as nM or µM Kd/Ki values) on the same "
            "free-energy scale (kcal/mol) used by docking engines."
        ),
        simple_analogy=(
            "Since Ki < 1 M for realistic drugs (e.g., nanomolar = 10⁻⁹ M), ln(Ki) is negative, which yields a "
            "negative ΔG—meaning binding releases free energy rather than costing energy."
        ),
        assumptions_and_limitations=[
            "Requires Ki in Molar (M); plugging in nM or µM directly without converting produces the wrong sign or magnitude.",
            "Valid for reversible thermodynamic binding equilibrium (ΔG°); IC50 is assay-dependent and equals Ki only under specific Cheng–Prusoff conditions.",
            "Comparing experimental ΔG to AutoDock 4.2.6 ΔG still carries force-field and solvent modeling error.",
        ],
        discdocknet_context=(
            "In DiscDockNet, AutoDock 4.2.6 estimates ΔG computationally (e.g., -10.59 kcal/mol), whereas curated ChEMBL "
            "assays report experimental concentrations like IC50 or EC50 in nM."
        ),
        keywords=["rt ln", "rtln", "delta g", "δg", "free energy formula", "calculate dg", "calculate delta g"],
    ),
    "concentration_unit_conversion": FormulaSpec(
        formula_id="concentration_unit_conversion",
        title="Concentration Unit Conversions (M, mM, µM, nM)",
        category="docking",
        what_it_calculates=(
            "Converts biochemical potency or binding constants consistently across Molar (M), millimolar (mM), "
            "micromolar (µM), and nanomolar (nM) scales."
        ),
        equation="1 M = 10³ mM = 10⁶ µM = 10⁹ nM",
        variables=[
            FormulaVariable("M", "Molar (mol/L)", "mol/L", "Base SI-derived concentration unit required inside thermodynamic formulas like ln(Ki)."),
            FormulaVariable("mM", "Millimolar", "10⁻³ M", "One thousandth of a Molar; typical of very weak fragments."),
            FormulaVariable("µM", "Micromolar", "10⁻⁶ M", "One millionth of a Molar; common moderate biochemical potency range."),
            FormulaVariable("nM", "Nanomolar", "10⁻⁹ M", "One billionth of a Molar; typical potent small-molecule activity range."),
        ],
        why_used=(
            "Scientific databases report ChEMBL/BindingDB measurements in nM or µM while thermodynamic equations require M. "
            "Unit mix-ups cause thousand-fold errors."
        ),
        simple_analogy=(
            "Think of the metric staircase: stepping down from M → mM → µM → nM multiplies by 1,000 at each step "
            "(like meters → millimeters), while stepping back up divides by 1,000 each step."
        ),
        assumptions_and_limitations=[
            "Pure unit scaling assumes well-mixed solution molarity (molecular weight is only needed when converting mg/mL to Molar).",
            "DiscDockNet preserves original curated activity units (such as nM) without altering source values.",
        ],
        discdocknet_context=(
            "DiscDockNet's compound_targets table stores preserved ChEMBL values in nM (for instance, Quercetin–MMP13 IC50 = 8460.0 nM = 8.46 µM)."
        ),
        keywords=["unit conversion", "convert", "micromolar", "nanomolar", "millimolar", "molar"],
    ),
    "hypergeometric_ora": FormulaSpec(
        formula_id="hypergeometric_ora",
        title="Hypergeometric Distribution & Over-Representation Analysis (ORA) P-value",
        category="enrichment",
        what_it_calculates=(
            "Computes the probability of observing k or more genes from a specific GO term or KEGG pathway "
            "in a study gene list purely by random chance without replacement."
        ),
        equation="p = Σ_{i=k}^{min(n,K)} [ C(K, i) · C(N − K, n − i) ] / C(N, n)",
        variables=[
            FormulaVariable("N", "Background gene count", "genes", "Total annotated genes in the reference universe (e.g., genome or custom IVDD background)."),
            FormulaVariable("K", "Term / pathway size", "genes", "Number of background genes belonging to that GO term or KEGG pathway."),
            FormulaVariable("n", "Input gene list size", "genes", "Number of study genes tested (e.g., 14 IVDD target genes)."),
            FormulaVariable("k", "Observed overlap count", "genes", "How many of your study genes fall inside that GO term or KEGG pathway."),
        ],
        why_used=(
            "Determines whether a biological process or pathway shows up in your target list far more often "
            "than expected by luck."
        ),
        simple_analogy=(
            "Imagine a jar with N marbles where K are teal (belong to 'ECM organization'). If you blindly draw n marbles "
            "without putting them back, the hypergeometric p-value is the chance of pulling at least k teal marbles purely by coincidence."
        ),
        assumptions_and_limitations=[
            "Enrichment shows statistical over-representation, NOT proof of pathway activation, suppression, or causality.",
            "Assumes genes are drawn independently, ignoring protein correlations and pathway topology.",
            "Results depend heavily on the background universe (N); DiscDockNet's imported g:Profiler GO and KEGG sets use custom IVDD-annotated backgrounds rather than the whole unannotated genome.",
        ],
        discdocknet_context=(
            "DiscDockNet imports g:Profiler ORA results in go_results (e.g., custom 1,896-gene IVDD background) and kegg_results (1,365-gene annotated IVDD background)."
        ),
        keywords=["hypergeometric", "over-representation", "ora", "enrichment p-value", "enrichment p value", "pathway p-value"],
    ),
    "benjamini_hochberg_fdr": FormulaSpec(
        formula_id="benjamini_hochberg_fdr",
        title="Benjamini–Hochberg False Discovery Rate (FDR) Correction",
        category="enrichment",
        what_it_calculates=(
            "Adjusts raw p-values across many simultaneous hypothesis tests to control the expected proportion "
            "of false positives (False Discovery Rate) among rejected hypotheses."
        ),
        equation="FDR_(i) = min_{j ≥ i} [ min(1, m · p_(j) / j) ],   threshold_(i) = (i / m) · α",
        variables=[
            FormulaVariable("m", "Total number of tests", "count", "How many GO terms or KEGG pathways were tested altogether."),
            FormulaVariable("i", "Ascending rank", "1 … m", "Rank of a term after sorting raw p-values from smallest (1) to largest (m)."),
            FormulaVariable("p_(i)", "Sorted raw p-value", "probability [0, 1]", "Uncorrected enrichment p-value at rank i."),
            FormulaVariable("α", "Target FDR level", "usually 0.05", "Maximum acceptable expected false-discovery fraction."),
        ],
        why_used=(
            "When testing thousands of GO terms or hundreds of KEGG pathways at once, ~5% would look 'significant' "
            "(p < 0.05) purely by coincidence. Benjamini–Hochberg filters out noise while keeping better statistical power than Bonferroni."
        ),
        simple_analogy=(
            "If you buy 1 lottery ticket vs. 2,000 tickets, winning once with 2,000 tries is much less surprising. "
            "Benjamini–Hochberg scales your bar stricter according to how many 'tickets' (terms) you tested."
        ),
        assumptions_and_limitations=[
            "Controls the False Discovery Rate (expected fraction of false positives among hits), not the family-wise error rate.",
            "Assumes independent or positively dependent test statistics (typical gene sets overlap, making BH slightly approximate).",
            "A low FDR indicates statistical confidence against random overlap, not biological effect size or therapeutic relevance.",
            "Note: g:Profiler (used for DiscDockNet's imported enrichment files) supports g:SCS as well as Benjamini–Hochberg FDR adjustments.",
        ],
        discdocknet_context=(
            "In DiscDockNet, go_results and kegg_results store both raw p_value and corrected fdr alongside is_significant."
        ),
        keywords=["benjamini", "hochberg", "fdr", "false discovery rate", "multiple testing", "adjusted p"],
    ),
    "network_density": FormulaSpec(
        formula_id="network_density",
        title="PPI Network Density (Undirected Graph)",
        category="ppi_network",
        what_it_calculates=(
            "Measures how tightly interconnected a network is by dividing the actual number of protein–protein "
            "edges by the maximum number of edges theoretically possible among those nodes."
        ),
        equation="D = (2 · E) / (N · (N − 1))",
        variables=[
            FormulaVariable("D", "Network density", "dimensionless [0, 1]", "0 means no connections; 1 means every protein connects to every other protein."),
            FormulaVariable("E", "Observed edges", "edges", "Number of unique undirected interaction links in the network."),
            FormulaVariable("N", "Number of nodes", "proteins", "Total protein nodes in the network (must be N ≥ 2)."),
        ],
        why_used=(
            "Summarizes whether your disease targets form a tightly coupled biological module (high density) "
            "versus scattered, largely independent proteins (low density)."
        ),
        simple_analogy=(
            "Imagine 14 people in a conference room. Maximum possible handshakes are (14 × 13) / 2 = 91. "
            "Network density is simply the percentage of possible handshakes that actually happened."
        ),
        assumptions_and_limitations=[
            "Applies to a simple undirected graph without self-loops or duplicate edges.",
            "High density in a small curated protein set (such as 14 IVDD targets) reflects focused target selection plus STRING multi-channel evidence—not necessarily direct physical binding between all pairs.",
        ],
        discdocknet_context=(
            "DiscDockNet's protein_interactions table holds STRING PPI edges across the 14 IVDD proteins."
        ),
        keywords=["network density", "graph density", "density"],
    ),
    "degree_centrality": FormulaSpec(
        formula_id="degree_centrality",
        title="Degree Centrality",
        category="ppi_network",
        what_it_calculates=(
            "Counts how many direct partners a protein interacts with (raw degree), or normalizes that count "
            "by the maximum possible partners (N − 1)."
        ),
        equation="C_D(v) = k_v / (N − 1)",
        variables=[
            FormulaVariable("k_v", "Node degree", "edges", "Number of direct interaction neighbors connected to protein v."),
            FormulaVariable("N", "Total nodes in network", "proteins", "Total proteins in the graph (so N − 1 is maximum possible neighbors)."),
            FormulaVariable("C_D(v)", "Normalized degree centrality", "dimensionless [0, 1]", "Fraction of all other proteins directly linked to v."),
        ],
        why_used=(
            "Quickly spots highly connected 'local hubs' that directly interact with many pathways or regulators."
        ),
        simple_analogy=(
            "Degree is simply how many friends a person has in a social network—the most intuitive measure of local popularity."
        ),
        assumptions_and_limitations=[
            "Measures only direct 1-hop connections; ignores whether neighbors are peripheral or critical bridges.",
            "Well-studied proteins (like TNF or IL6) often have inflated degree simply because more papers study them (literature bias in STRING).",
        ],
        discdocknet_context=(
            "Computed directly inside DiscDockNet's PPI network view and included alongside MCC, Betweenness, Closeness, and Consensus in hub_genes."
        ),
        keywords=["degree centrality", "what is degree"],
    ),
    "betweenness_centrality": FormulaSpec(
        formula_id="betweenness_centrality",
        title="Betweenness Centrality",
        category="ppi_network",
        what_it_calculates=(
            "Measures how frequently a protein sits along the shortest signaling paths connecting other pairs of proteins in the network."
        ),
        equation="C_B(v) = Σ_{s≠v≠t} [ σ_{st}(v) / σ_{st} ]   (normalized by (N−1)(N−2)/2 in undirected graphs)",
        variables=[
            FormulaVariable("σ_{st}", "Total shortest paths", "paths", "Number of shortest-length paths between nodes s and t."),
            FormulaVariable("σ_{st}(v)", "Shortest paths via v", "paths", "Number of those shortest paths that pass through protein v."),
            FormulaVariable("N", "Number of nodes", "proteins", "Used for normalization in undirected networks (N ≥ 3)."),
        ],
        why_used=(
            "Identifies molecular 'bottlenecks' or bridges linking distinct functional clusters (such as inflammation and ECM degradation) "
            "even if their total edge count isn't the highest."
        ),
        simple_analogy=(
            "Think of a bridge crossing a river between two halves of a city: almost every fast route from side A to side B must cross that bridge."
        ),
        assumptions_and_limitations=[
            "Assumes biological signaling travels preferentially along unweighted shortest paths, which oversimplifies real biochemical kinetics and concentration fluxes.",
            "Sensitive to small changes in edge confidence thresholds.",
        ],
        discdocknet_context=(
            "Stored in DiscDockNet's hub_genes table from cytoHubba Betweenness rankings."
        ),
        keywords=["betweenness"],
    ),
    "closeness_centrality": FormulaSpec(
        formula_id="closeness_centrality",
        title="Closeness Centrality",
        category="ppi_network",
        what_it_calculates=(
            "Measures how short the average shortest-path distance is from a given protein to all other reachable proteins in the network."
        ),
        equation="C_C(v) = (N − 1) / Σ_{u≠v} d(v, u)",
        variables=[
            FormulaVariable("d(v, u)", "Shortest-path distance", "hops (edges)", "Minimum number of edges required to walk from protein v to protein u."),
            FormulaVariable("N", "Number of nodes", "proteins", "Total connected nodes considered."),
            FormulaVariable("C_C(v)", "Closeness centrality", "dimensionless (0, 1]", "1.0 means directly connected to every single other protein in 1 hop."),
        ],
        why_used=(
            "Highlights proteins positioned centrally enough to propagate perturbations or signals rapidly across the whole network."
        ),
        simple_analogy=(
            "Like choosing a central warehouse in a city: it takes fewer average delivery stops to reach every neighborhood."
        ),
        assumptions_and_limitations=[
            "Standard closeness becomes undefined or distorted if a network breaks into disconnected components (isolated nodes have infinite distance).",
            "Topological hops ignore edge weights, reaction rates, and cellular compartmentalization.",
        ],
        discdocknet_context=(
            "Stored in DiscDockNet's hub_genes table from cytoHubba Closeness centrality calculations."
        ),
        keywords=["closeness"],
    ),
    "clustering_coefficient": FormulaSpec(
        formula_id="clustering_coefficient",
        title="Local Clustering Coefficient",
        category="ppi_network",
        what_it_calculates=(
            "Measures how strongly a protein's immediate neighbors also interact with one another, forming tight triangles or functional complexes."
        ),
        equation="C_i = (2 · e_i) / (k_i · (k_i − 1))   (for degree k_i ≥ 2)",
        variables=[
            FormulaVariable("e_i", "Edges between neighbors", "edges", "Number of direct links connecting pairs among node i's neighbors."),
            FormulaVariable("k_i", "Node degree", "neighbors", "Total direct interaction partners of node i (must be ≥ 2)."),
            FormulaVariable("C_i", "Local clustering coefficient", "dimensionless [0, 1]", "1 means every neighbor also connects to every other neighbor (a complete clique)."),
        ],
        why_used=(
            "Reveals whether a target participates in tightly knit biological complexes or signaling triangles versus acting as a star-like hub between unconnected partners."
        ),
        simple_analogy=(
            "If you have 4 friends, how many of your friends are also friends with each other? If everyone knows everyone, your clustering coefficient is 1.0."
        ),
        assumptions_and_limitations=[
            "Defined as 0 when a node has fewer than 2 neighbors (k_i < 2).",
            "High clustering can reflect shared protein complex membership—or overlapping co-annotation in databases like STRING.",
        ],
        discdocknet_context=(
            "Used conceptually alongside PPI density and cytoHubba rankings to interpret modular protein complexes in DiscDockNet."
        ),
        keywords=["clustering coefficient", "clustering"],
    ),
    "sample_mean": FormulaSpec(
        formula_id="sample_mean",
        title="Arithmetic Mean (Average)",
        category="statistics",
        what_it_calculates=(
            "Finds the central average value of a set of numerical measurements by summing all observations and dividing by the count."
        ),
        equation="x̄ = (1 / n) · Σ_{i=1}^{n} x_i",
        variables=[
            FormulaVariable("x̄", "Sample mean", "same units as x_i", "Arithmetic average of the dataset."),
            FormulaVariable("x_i", "Individual observation", "measurement units", "Each numerical value in the sample."),
            FormulaVariable("n", "Sample size", "count", "Total number of observations (n ≥ 1)."),
        ],
        why_used=(
            "Summarizes typical binding energies across compounds or targets, or baseline distribution of experimental measurements."
        ),
        simple_analogy=(
            "If 5 researchers pool their scores and split them equally, each gets the arithmetic mean."
        ),
        assumptions_and_limitations=[
            "Sensitive to extreme outliers—one unusually large or small value can pull the mean away from the typical middle (median).",
            "Do not average incompatible endpoints together (for instance, never average IC50 with Kd or docking energy).",
        ],
        discdocknet_context=(
            "Useful for summarizing docking binding energies across a target or compound without mixing different assay types."
        ),
        keywords=["mean", "average"],
    ),
    "standard_deviation": FormulaSpec(
        formula_id="standard_deviation",
        title="Standard Deviation (Spread Around the Mean)",
        category="statistics",
        what_it_calculates=(
            "Quantifies how widely individual measurements scatter around their arithmetic mean, reported in the original measurement units."
        ),
        equation="s = √[ (1 / (n − 1)) · Σ_{i=1}^{n} (x_i − x̄)² ]",
        variables=[
            FormulaVariable("s", "Sample standard deviation", "same units as x_i", "Typical spread distance from the mean (uses n − 1 Bessel correction)."),
            FormulaVariable("x_i", "Individual observation", "measurement units", "Each value in the sample."),
            FormulaVariable("x̄", "Sample mean", "measurement units", "Arithmetic average of the n observations."),
            FormulaVariable("n", "Sample size", "count", "Requires n ≥ 2 for sample standard deviation."),
        ],
        why_used=(
            "Tells you whether values cluster tightly near the average (low variability) or span a wide range (high spread)."
        ),
        simple_analogy=(
            "Two targets can both have a mean docking score of -8.0 kcal/mol, but one might cluster tightly (-7.9 to -8.1) while another ranges from -5.5 to -10.5—standard deviation captures that spread."
        ),
        assumptions_and_limitations=[
            "Most informative for roughly symmetric distributions; skewed data (such as raw IC50s across orders of magnitude) is often better summarized on log scale or by median/IQR.",
            "Sample SD divides by n − 1 (unbiased variance estimate), whereas population SD divides by N.",
        ],
        discdocknet_context=(
            "Helps assess docking score variability across replicates, ligands, or targets."
        ),
        keywords=["standard deviation", "std dev", "stdev", "sd formula"],
    ),
    "probability_basics": FormulaSpec(
        formula_id="probability_basics",
        title="Classical Probability",
        category="statistics",
        what_it_calculates=(
            "Quantifies the likelihood of an event occurring as a ratio between 0 (impossible) and 1 (certain)."
        ),
        equation="P(A) = favorable outcomes / total equally likely outcomes",
        variables=[
            FormulaVariable("P(A)", "Probability of event A", "dimensionless [0, 1]", "Fraction or percentage chance of observing event A."),
            FormulaVariable("favorable", "Favorable outcomes", "count", "Number of cases satisfying event A."),
            FormulaVariable("total", "Sample space size", "count (> 0)", "Total possible equally likely outcomes."),
        ],
        why_used=(
            "Forms the foundation for enrichment p-values, permutation tests, and false-discovery control."
        ),
        simple_analogy=(
            "Pulling 1 heart from a standard 52-card deck has probability 13/52 = 0.25 (25%)."
        ),
        assumptions_and_limitations=[
            "Simple counting assumes equally likely, independent outcomes—biological networks and pathways violate independence, which is why enrichment tests use carefully constructed backgrounds.",
        ],
        discdocknet_context=(
            "Underlying intuition behind hypergeometric enrichment p-values and statistical thresholds in DiscDockNet."
        ),
        keywords=["probability"],
    ),
    "statistical_significance": FormulaSpec(
        formula_id="statistical_significance",
        title="Statistical Significance vs. Biological Importance",
        category="statistics",
        what_it_calculates=(
            "Evaluates whether an observed result (such as gene-set overlap) is unlikely to be explained by random chance alone under a null hypothesis (typically p < α or FDR < α)."
        ),
        equation="Reject H₀ if p-value < α   (or adjusted FDR < α, commonly α = 0.05)",
        variables=[
            FormulaVariable("p-value", "Tail probability under H₀", "probability [0, 1]", "Probability of seeing results at least as extreme as observed if only random chance acted."),
            FormulaVariable("α", "Significance level", "usually 0.05", "Pre-chosen threshold for acceptable Type I (false positive) risk."),
            FormulaVariable("FDR", "Multiple-testing adjusted p", "probability [0, 1]", "Corrected value (e.g., Benjamini–Hochberg) controlling false discoveries across many tests."),
        ],
        why_used=(
            "Provides a disciplined filter separating reproducible statistical signals from random sampling noise in high-throughput enrichment."
        ),
        simple_analogy=(
            "Think of statistical significance as whether a microphone picks up a real voice above static noise—whereas biological importance is whether what the person said actually matters."
        ),
        assumptions_and_limitations=[
            "Statistical significance (e.g., p = 1e-6) does NOT measure effect size, biological mechanism, or clinical utility.",
            "With very large backgrounds or repeated tests, tiny unadjusted p-values can arise easily—always inspect FDR and biological plausibility.",
            "Non-significance (p ≥ 0.05) means insufficient statistical evidence, NOT proof of zero biological effect (especially in small datasets).",
        ],
        discdocknet_context=(
            "DiscDockNet flags significant GO terms and KEGG pathways using is_significant alongside raw p_value and corrected fdr."
        ),
        keywords=["statistical significance", "significance", "p-value", "p value", "alpha"],
    ),
}
