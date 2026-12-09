"""Parse local SDF files (and optionally use RDKit when installed) to produce 2D SVG depictions."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from xml.sax.saxutils import escape

try:
    from rdkit import Chem
    from rdkit.Chem import AllChem, Descriptors, rdMolDescriptors
    from rdkit.Chem.Draw import rdMolDraw2D

    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False


ELEMENT_COLORS: Dict[str, str] = {
    "O": "#dc2626",
    "N": "#2563eb",
    "S": "#d97706",
    "P": "#9333ea",
    "F": "#059669",
    "Cl": "#059669",
    "Br": "#b45309",
    "I": "#7c3aed",
}


def _render_with_rdkit(sdf_path: Path) -> Optional[str]:
    if not RDKIT_AVAILABLE:
        return None
    supplier = Chem.SDMolSupplier(str(sdf_path), removeHs=True)
    mol = next((m for m in supplier if m is not None), None)
    if mol is None:
        return None
    AllChem.Compute2DCoords(mol)
    drawer = rdMolDraw2D.MolDraw2DSVG(320, 210)
    drawer.drawOptions().clearBackground = False
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    return drawer.GetDrawingText()


def _parse_v2000_molblock(sdf_path: Path) -> Tuple[List[Tuple[float, float, float, str]], List[Tuple[int, int, int]]]:
    lines = sdf_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    if len(lines) < 5:
        return [], []

    counts_line = lines[3]
    try:
        num_atoms = int(counts_line[0:3].strip())
        num_bonds = int(counts_line[3:6].strip())
    except ValueError:
        return [], []

    atoms: List[Tuple[float, float, float, str]] = []
    for idx in range(4, min(4 + num_atoms, len(lines))):
        line = lines[idx]
        try:
            x = float(line[0:10].strip())
            y = float(line[10:20].strip())
            z = float(line[20:30].strip())
            elem = line[31:34].strip() or "C"
            atoms.append((x, y, z, elem))
        except ValueError:
            atoms.append((0.0, 0.0, 0.0, "C"))

    bonds: List[Tuple[int, int, int]] = []
    bond_start = 4 + num_atoms
    for idx in range(bond_start, min(bond_start + num_bonds, len(lines))):
        line = lines[idx]
        try:
            a1 = int(line[0:3].strip()) - 1
            a2 = int(line[3:6].strip()) - 1
            btype = int(line[6:9].strip())
            bonds.append((a1, a2, btype))
        except ValueError:
            continue

    return atoms, bonds


def _render_v2000_svg(sdf_path: Path) -> Optional[str]:
    """Render a clean heavy-atom 2D SVG projection directly from a V2000 SDF file."""
    atoms, bonds = _parse_v2000_molblock(sdf_path)
    if not atoms:
        return None

    heavy_indices = [i for i, (_, _, _, el) in enumerate(atoms) if el != "H"]
    if not heavy_indices:
        heavy_indices = list(range(len(atoms)))

    heavy_map = {orig: new_i for new_i, orig in enumerate(heavy_indices)}
    coords = [(atoms[i][0], atoms[i][1], atoms[i][3]) for i in heavy_indices]

    xs = [c[0] for c in coords]
    ys = [c[1] for c in coords]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    width, height = 320.0, 200.0
    pad = 26.0
    span_x = max(max_x - min_x, 1e-3)
    span_y = max(max_y - min_y, 1e-3)
    scale = min((width - 2 * pad) / span_x, (height - 2 * pad) / span_y)

    cx = (min_x + max_x) / 2.0
    cy = (min_y + max_y) / 2.0

    projected: List[Tuple[float, float, str]] = []
    for x, y, el in coords:
        px = width / 2.0 + (x - cx) * scale
        py = height / 2.0 - (y - cy) * scale
        projected.append((px, py, el))

    svg_parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {int(width)} {int(height)}" width="100%" height="100%" role="img" aria-label="2D molecular structure">',
        '<rect width="100%" height="100%" fill="transparent" />',
    ]

    for a1, a2, btype in bonds:
        if a1 not in heavy_map or a2 not in heavy_map:
            continue
        i1, i2 = heavy_map[a1], heavy_map[a2]
        x1, y1, _ = projected[i1]
        x2, y2, _ = projected[i2]
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length, dx / length

        if btype == 2:
            off = 2.1
            svg_parts.append(
                f'<line x1="{x1 + nx * off:.2f}" y1="{y1 + ny * off:.2f}" '
                f'x2="{x2 + nx * off:.2f}" y2="{y2 + ny * off:.2f}" '
                'stroke="#1e3a5f" stroke-width="1.6" stroke-linecap="round" />'
            )
            svg_parts.append(
                f'<line x1="{x1 - nx * off:.2f}" y1="{y1 - ny * off:.2f}" '
                f'x2="{x2 - nx * off:.2f}" y2="{y2 - ny * off:.2f}" '
                'stroke="#1e3a5f" stroke-width="1.6" stroke-linecap="round" />'
            )
        elif btype == 3:
            for off in (-3.0, 0.0, 3.0):
                svg_parts.append(
                    f'<line x1="{x1 + nx * off:.2f}" y1="{y1 + ny * off:.2f}" '
                    f'x2="{x2 + nx * off:.2f}" y2="{y2 + ny * off:.2f}" '
                    'stroke="#1e3a5f" stroke-width="1.4" stroke-linecap="round" />'
                )
        else:
            svg_parts.append(
                f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
                'stroke="#1e3a5f" stroke-width="1.8" stroke-linecap="round" />'
            )

    for px, py, el in projected:
        if el == "C":
            continue
        color = ELEMENT_COLORS.get(el, "#0f766e")
        svg_parts.append(
            f'<circle cx="{px:.2f}" cy="{py:.2f}" r="7.5" fill="#ffffff" />'
        )
        svg_parts.append(
            f'<text x="{px:.2f}" y="{py + 3.8:.2f}" text-anchor="middle" '
            f'font-family="Inter, Arial, sans-serif" font-size="10.5" font-weight="700" '
            f'fill="{color}">{escape(el)}</text>'
        )

    svg_parts.append("</svg>")
    return "\n".join(svg_parts)


def generate_structure_svg(sdf_path: Path) -> Optional[str]:
    """Generate an SVG depiction for a compound SDF file using RDKit if available or V2000 fallback."""
    if not sdf_path.exists():
        return None
    svg = _render_with_rdkit(sdf_path)
    if svg:
        return svg
    return _render_v2000_svg(sdf_path)


def extract_rdkit_properties(sdf_path: Path) -> Optional[Dict[str, object]]:
    """Compute exact RDKit descriptors from SDF when RDKit is available."""
    if not RDKIT_AVAILABLE or not sdf_path.exists():
        return None
    supplier = Chem.SDMolSupplier(str(sdf_path), removeHs=True)
    mol = next((m for m in supplier if m is not None), None)
    if mol is None:
        return None
    return {
        "molecular_formula": rdMolDescriptors.CalcMolFormula(mol),
        "molecular_weight": round(float(Descriptors.MolWt(mol)), 2),
        "smiles": Chem.MolToSmiles(mol),
        "logp": round(float(Descriptors.MolLogP(mol)), 2),
        "hbd": int(rdMolDescriptors.CalcNumHBD(mol)),
        "hba": int(rdMolDescriptors.CalcNumHBA(mol)),
        "tpsa": round(float(rdMolDescriptors.CalcTPSA(mol)), 1),
        "rotatable_bonds": int(rdMolDescriptors.CalcNumRotatableBonds(mol)),
    }
