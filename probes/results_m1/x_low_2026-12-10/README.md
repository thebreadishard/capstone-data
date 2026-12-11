# TASKS 382: why a writing of the molecule still moves v1.6's bands (10 Dec 2026)

The invariance gate of 10 Dec (`../invariance_gate_2026-12-10/`) failed v1.6 on listings and tie swaps: diphenyl ether 2.445 cm⁻¹
(seed mean 2.009), diphenylacetylene 1.631, 9-methylanthracene 0.434, every failure naming `x_low` among the inputs that differ.

## Cause

`x_low` is downstream. The cause is the order the primitives are built in under `--angle-choice canonical`:
`internal_coords.canonical_order` takes RDKit's canonical ranks on the bond graph and lets RDKit break ties, which follows the input
order. Graph-equivalent atoms need not be equivalent in space (a twisted phenyl ring's two ortho carbons, one nearer the other ring),
so another writing builds other angles at those centres; pairs then also arrive reversed, swapping F_pp and F_qq in `x_low`.

`xlow_tiebreak.py` over every listing and tie of gate_v16.json: every presentation that moves a band has a different canonical order,
and every presentation with the same canonical order moves 0.000 cm⁻¹ (`xlow_gate_read2.py` splits the failures by kind).

## Repair (branch `x-low-canonical`, worktree `CapstonePlan-wt-xlow`; v1.6 untouched)

A new angle choice `canonical_spatial` (`internal_coords.spatial_order`): RDKit's graph classes split by each atom's distances to
every class until stable (`TIE_DISTANCE_BOHR` = 1e-3); a class that still ties is equivalent in space, so one atom is set apart and
the classes are refined again, until every atom stands alone. `canonical` is built exactly as before; `build_order` is the one
dispatch for the loader, the pair builder and the parity. Tests: `tests/test_internal_coords.py` (the spatial order lands on the same
atoms in 12 writings of a twisted diphenyl ether where the canonical one moves; the same B in every writing; no ties → the canonical
order; phenanthrene's feature set; the tolerance).

## Measured

v1.6's seed-0 network on the gate's listings and ties, inputs built both ways (`xlow_band_gate.py`, `xlow_band_gate.json`; an
invariance test, not an accuracy one — the network trained on canonical inputs), largest band shift in cm⁻¹:

| molecule | canonical | canonical_spatial |
|---|---|---|
| diphenyl ether | 2.396 | 0.001 |
| 9-methylanthracene | 0.434 | 0.000 |
| diphenylacetylene | 0.157 | 0.157 |
| benzene | 0.038 | 0.038 |
| 2-methylnaphthalene | 0.034 | 0.000 |
| 2-F-benzotrifluoride | 0.022 | 0.000 |
| 1-methylnaphthalene | 0.015 | 0.000 |
| biphenyl | 0.011 | 0.000 |
| nitrophenanthrene | 0.006 | 0.000 |
| benzonitrile | 0.001 | 0.001 |
| thiazole-5-carbaldehyde | 0.000 | 0.000 |

Inputs as a set (`xlow_input_gate.py`, `xlow_input_gate.json`; the first run, before one-atom-at-a-time, in
`xlow_input_gate_first.json`): the column-sorted `x_low` of a writing against the stored one falls from 1.6e-2 to 1.8e-5 on
9-methylanthracene and from 9.8e-3 to 8.8e-4 on diphenyl ether. The gate's own input verdict still counts a symmetry image as a
failure (benzene, benzonitrile, biphenyl).

## After review (10 Dec, late)

Two review rounds changed the method: ties are connected components (transitive) at 1e-8 bohr — any tolerance from 1e-4 to 1e-2 merged atoms that differ once one atom is set apart, and the tie-break followed the writing again — and the parts of a class are ordered on a 1e-9 grid, so an exactly symmetric geometry keeps its order under rotation. On the final code v1.6's seed 0 moves no band: 0.000 cm⁻¹ on all eleven (`xlow_band_gate_after_review.json`), diphenylacetylene and benzene included. The two residues below are therefore closed.

## Open (as first written)

- Diphenylacetylene 0.157 on seed 0 (the gate's 1.631 is another seed) does not change: another cause, probably its linear centres.
- Benzene 0.038 under symmetry images: the network is not exactly invariant to an image of the primitive set.
- Using it needs a training on `canonical_spatial` inputs (v1.7 candidate): the primitive set changes for every molecule with
  graph ties.

## Decimals (TASKS 388, 10 Dec 23:0x)

`noise_band_gate.py`: the same molecule written at 6/5/4 decimals (Å) or with 1e-5 bohr of noise; v1.6 seed 0, largest band change
(cm⁻¹). canonical_spatial: benzene 0.454, benzonitrile 0.196, diphenylacetylene 0.168, the rest ≤ 0.014; canonical: ≤ 0.014.

Cause, in three steps:
1. `sym_proto.py`: ordering on the geometry averaged over its approximate symmetries (distances kept to 1e-2 bohr) removes the decimals
   effect (≤ 0.014) but brings back the listing residues (benzene 0.038, diphenylacetylene 0.157).
2. `sym_diag.py`: every presentation that moves the bands has another primitive set (unmatched rows, reversed pairs); every one judged
   an image moves nothing (0.000). `sym_asym.py`: the stored data are not exactly symmetric — geometry up to 1.5e-3 bohr
   (2-methylnaphthalene; benzene 2.8e-4, diphenylacetylene 6.9e-4), low-level Hessian up to 3.5e-4 relative. A tie between
   symmetric atoms is therefore broken either by the listing (an image built on data that are not quite symmetric: another answer) or by
   the noise (decimals). No order can remove both.
3. `sym_full.py`: the molecule symmetrized as a whole — geometry and low-level Hessian averaged over its symmetries, the order taken from
   it, each writing symmetrized the same way. All eleven: presentations 0.000; decimals ≤ 0.014 (the rounding's real geometry change,
   as under canonical).

Route for v1.8: symmetrize the molecule (geometry and low-level Hessian; the label Hessian too, for the training target) over the
symmetries it has within 1e-2 bohr before its inputs are built, in training and in inference; order on the symmetrized geometry.
