# HexSolid vs Mint3D Gap Checklist

This checklist captures the key implementation pieces in Mint3D that are important
for reproducing the solver behavior, and can be used to audit HexSolid.

## 1) Optimization architecture
- [ ] Two-level solve loop: outer continuation + inner Newton steps.
- [ ] Continuation updates integrability penalty over outer iterations.
- [ ] Persist per-iteration logs for diagnostics/replay.

## 2) Variable parameterization and constraints
- [ ] Frame variable layout is 9 DOFs per tet (3 vectors).
- [ ] Boundary-layer extension or equivalent mechanism for robust boundary handling.
- [ ] Hard boundary constraints enforced via projected/free-DOF optimization.
- [ ] Gradient and Hessian are projected into reduced variable space.

## 3) Core energies used in optimization
- [ ] Symmetric smoothness energy.
- [ ] Symmetric integrability (MiNT) energy.
- [ ] Unit norm penalty.
- [ ] Scaled Jacobian / orthogonality penalty.
- [ ] Optional fit / viscosity / feature-alignment terms.

## 4) Discrete frame matching (combing)
- [ ] Per-face optimal permutation/sign alignment between adjacent tets.
- [ ] Distinct "as smooth as possible" and "as integrable as possible" permutations.
- [ ] Optional combed smoothness and combed integrability terms.
- [ ] Confirm whether combed terms are in objective or only in diagnostics.

## 5) Numerical safety / stability
- [ ] Inverted-frame correction (determinant sign checks) before/within optimization.
- [ ] Reasonable line search and Newton regularization.
- [ ] Optional PSD projection for local Hessians where needed.

## 6) Data pipeline / usability
- [ ] Save intermediate frame fields and scalar logs.
- [ ] Ability to resume from logged state.
- [ ] Viewer-side metrics for smoothness/integrability diagnostics.

## How to use
1. Mark each line for HexSolid as: Present / Partial / Missing.
2. Prioritize implementing all missing items in sections 1-3 first.
3. Then add section 4 if your target behavior needs combing-aware objective terms.
4. Use section 5 for robustness hardening and section 6 for workflow parity.

## Optional: run a quick automated triage
If HexSolid is available on local disk, run:

```bash
python3 scripts/compare_hexsolid_mint.py --hexsolid /path/to/HexSolid --mint /workspace/Mint3D
```

This reports coarse pattern-level parity for core solver features and highlights likely gaps.
