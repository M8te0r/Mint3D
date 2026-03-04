#!/usr/bin/env python3
"""Quick structural parity checker between Mint3D and a local HexSolid checkout.

Usage:
  python scripts/compare_hexsolid_mint.py --hexsolid /path/to/HexSolid [--mint /workspace/Mint3D]
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys
from dataclasses import dataclass


@dataclass
class Check:
    name: str
    mint_patterns: list[str]
    hex_patterns: list[str]


def has_pattern(root: pathlib.Path, pattern: str) -> bool:
    regex = re.compile(pattern)
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() not in {".h", ".hpp", ".hh", ".c", ".cc", ".cpp", ".cxx", ".py", ".cmake", ""}:
            continue
        try:
            txt = p.read_text(errors="ignore")
        except Exception:
            continue
        if regex.search(txt):
            return True
    return False


def match_any(root: pathlib.Path, patterns: list[str]) -> bool:
    return any(has_pattern(root, pat) for pat in patterns)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hexsolid", required=True, help="Path to local HexSolid repo")
    ap.add_argument("--mint", default="/workspace/Mint3D", help="Path to local Mint3D repo")
    args = ap.parse_args()

    mint = pathlib.Path(args.mint).resolve()
    hexs = pathlib.Path(args.hexsolid).resolve()

    if not mint.exists():
        print(f"[ERROR] Mint path does not exist: {mint}")
        return 2
    if not hexs.exists():
        print(f"[ERROR] HexSolid path does not exist: {hexs}")
        return 2

    checks = [
        Check(
            "Outer continuation + inner Newton",
            [r"lambda_penalty", r"NewtonSolver", r"SolveSmoothFrames"],
            [r"lambda_penalty", r"Newton", r"outer.*iter", r"continuation"],
        ),
        Check(
            "Projected/free-DOF constrained solve",
            [r"Projection", r"ProjectVector", r"ProjectMatrix", r"free_dofs"],
            [r"Projection", r"ProjectVector", r"free_dofs", r"fixed.*dof"],
        ),
        Check(
            "Symmetric smoothness energy",
            [r"ComputeSmoothnessEnergy", r"b_smooth_sym"],
            [r"SmoothnessEnergy", r"dirichlet", r"b_smooth"],
        ),
        Check(
            "Symmetric integrability (MiNT) energy",
            [r"ComputeIntegrabilityEnergy", r"b_int_sym", r"w_mint"],
            [r"Integrability", r"b_int", r"w_mint|lambda"],
        ),
        Check(
            "Combing/permutation",
            [r"ComputePermutations", r"ComputeOptimalPermutationMatrix", r"combed"],
            [r"Permutation", r"combed", r"matching"],
        ),
        Check(
            "Determinant inversion guard",
            [r"det < 0", r"Inverted frames detected"],
            [r"det\s*<\s*0", r"invert", r"flip"],
        ),
        Check(
            "Logging and replay artifacts",
            [r"logToFile", r"create_directories", r"outer_iters|inner_iters"],
            [r"log", r"create_directories|mkdir", r"iter"],
        ),
    ]

    print(f"Mint root    : {mint}")
    print(f"HexSolid root: {hexs}\n")
    print("Check, Mint, HexSolid")
    missing = []
    for c in checks:
        m = match_any(mint, c.mint_patterns)
        h = match_any(hexs, c.hex_patterns)
        print(f"{c.name}, {'yes' if m else 'no'}, {'yes' if h else 'no'}")
        if m and not h:
            missing.append(c.name)

    print("\nPotential gaps (present in Mint signal, not found in HexSolid patterns):")
    if not missing:
        print("- none (pattern scan did not detect obvious gaps)")
    else:
        for g in missing:
            print(f"- {g}")

    print("\n[Note] This is a pattern-based triage tool, not a semantic proof.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
