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

## Built: `--symmetrize` (branch `symmetrize-molecule`, 11 Dec 08:2x)

`m05/molecular_symmetry.py` averages a molecule over its symmetries within 1e-2 bohr (a planar one also over its plane's reflection);
`m05/symmetrize_corpus.py` writes the corpus's symmetric copy; a model trained with `--symmetrize` symmetrizes what it reads.

| check | script | result |
|---|---|---|
| conventions | `ms_check.py` | the eleven gate molecules: stored Hessian 4.5e-5 to 7.3e-4 and APT 2.7e-5 to 9.3e-4 from symmetric (relative), ≤ 2e-15 after averaging; benzene 24 maps |
| switch off | `sym_pin.py` | v1.7's recipe's inputs, master against the branch: 220 arrays, 0 differ (bit for bit) |
| switch on, inputs | `sym_onpath.py` | v1.7's recipe with `--symmetrize`: every rotation, mirror, listing, tie swap and other-decimals writing of the eleven passes; without the switch the other-decimals writings fail 7 of 11 |
| the corpus | `m05/symmetrize_corpus.py`, `sym_moves.py` | 1,368 folders in 37 s: 1,362 written, 6 refused (no geometry.json); maps 1: 543, 2: 738, 4: 65, 8: 13, 12: 1, 24: 2; an atom moved > 1e-3 bohr in 154 molecules, > 3e-3 in 54, > 5e-3 in 13 (largest 8.7e-3, P3c_331729cd47, made planar; its B3LYP Hessian changes 5.2e-3 relative) |
| trainer smoke | `v18_smoke.py` | v1.8's argv with `--smoke`, seed 0: exit 0 in 434 s, the record carries `symmetrize: True` |
| bands, real path | `v18_smoke_read.py` | the smoke model through `rungC_infer`: presentations ≤ 0.0001 cm⁻¹, other decimals ≤ 0.0044 cm⁻¹ (thiazole-5-carbaldehyde), all eleven |

## Labels and tolerance (TASKS 389, 11 Dec 09:2x; the user: 'Ja, meet het')

The label is ωB97X − B3LYP harmonic wavenumber per mode (modes sorted); 1,303 molecules without an imaginary mode; `label_tol.py`
(12 s, read-only), `label_tol_read.py`, `label_holdout.py`, `gate_tol.py`.

| tolerance (bohr) | molecules with a symmetry | an atom moved > 1e-3 bohr | label moves > 0.1 cm⁻¹ | > 0.5 | > 1.0 |
|---|---|---|---|---|---|
| 1e-3 | 659 | 5 | 64 | 19 | 10 |
| 3e-3 | 739 | 67 | 79 | 20 | 10 |
| 1e-2 | 819 | 154 | 108 | 27 | 13 |

- The large changes are the stored Hessians, not the tolerance: 19 molecules move > 0.5 cm⁻¹ already at 1e-3. Of those 13 carry a
  finite-difference Hessian (69 of the 1,303 do), 2.7e-3 to 9.8e-3 from symmetric against 4e-5 to 2.4e-4 for the analytic ones; the
  other six are analytic, their mode at 30 to 305 cm⁻¹ (largest B_15fb05c549, 1.25 cm⁻¹ at 236). Largest of all: A2_8fbcbe2d29, 4.59.
- 1e-2 against 3e-3 adds seven molecules above 0.5 cm⁻¹, each moved 1.8e-3 to 8.7e-3 bohr (P3c_331729cd47 0.93, A2_bd2f772579 1.87).
- The gate's eleven molecules get the same group at 2e-3, 3e-3 and 1e-2; at 1e-3 A_69789470db loses its mirror (moved 1.1e-3).
- The hold-outs' labels as a whole (RMS over all modes of the change): (a) 0.054 cm⁻¹ at 3e-3, 0.062 at 1e-2 (largest mode 0.82,
  A_541c53d1a5); (b) 0.012 at 3e-3, 0.026 at 1e-2. v1.6 seed 0's error there is 1.304 and 1.611 cm⁻¹, so a read on the other label set
  cannot move a hold-out's RMS by more than 0.06 cm⁻¹ for an unchanged prediction. Not measured: the bound per family cell.

## Tolerance 3e-3 bohr (11 Dec 09:4x; the user's decision, branch commit 2447b602)

`sym_onpath.py` again: passed, every decimals row same. `sym_pin.py`: 220 arrays, 0 differ from master. The corpus rewritten in the
worktree (`sym_moves.py`): 1,362 folders, 0 refused; an atom moved > 1e-4 bohr in 338, > 1e-3 in 67, > 3e-3 in 7, > 5e-3 in 1 (largest
5.3e-3, B_05aa97d0f9). The reviewer's run of `input_invariance.check_molecule` on ten molecules with a near-symmetry between 3e-3 and
1e-2 or at the edge: all rows same or image.
