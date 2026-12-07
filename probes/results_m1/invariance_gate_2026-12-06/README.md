# The invariance gate's baseline on v1.5 — 6 Dec 2026 (TASKS 349)

`probes/invariance_gate.py` on the carried v1.5 networks (c07, release and measurement kinds, three seeds each), run spec
`invariance_gate_v15` (third launch, 15:23–15:32; the first two stopped on the gate's own band comparison: a soft mode crossing the
20 cm⁻¹ cut changed the count, then the six rigid modes' numerical noise moved 0.05–0.1 cm⁻¹ under a pure rotation — the gate now drops
the six smallest by size). Eleven molecules, 8 rotations, the mirror twice, 12 listings, up to 4 tie swaps. No training, no QC.

- `gate_v15.json` — every presentation: its listing, det M, every input gap under the declared gauge, the band gaps per kind.
- `gate_v15.md` — one line per molecule and kind of presentation (the printed column is the release networks' seed mean).
- `dpa_check.py`, `dpa_check.log` — why diphenylacetylene's gaps reach 1e13 cm⁻¹.

**Verdict: FAIL, as expected before the repair.** Largest printed band change (release seed mean, cm⁻¹):

| | rotation | mirror | listing | tie swap |
|---|---|---|---|---|
| benzonitrile (linear group) | 3.71 | 2.23 | 5.90 | 1.14 |
| 9-methylanthracene | 0.000 | 1.13 (31.9 one seed) | 31.0 | 0.07 |
| diphenyl ether | 0.000 | 5.88 | 14.8 | 0.000 |
| 2-F-benzotrifluoride | 0.000 | 0.24 | 5.05 | 0.004 |
| biphenyl | 0.000 | 1.09 | 9.27 | 0.32 |
| nitrophenanthrene | 0.000 | 0.52 | 13.7 | 0.53 |
| 2-methylnaphthalene | 0.000 | 0.35 | 6.11 | 0.03 |
| 1-methylnaphthalene | 0.000 | 0.24 | 5.71 | 0.01 |
| benzene | 0.000 | 0.02 | 6.76 | 0.001 |
| thiazole-5-carbaldehyde (control) | 0.000 | 0.90 | 18.6 | — (no ties) |

**What fails, by input** (the gate's last column):
- **Listing, every molecule:** `primitives_unmatched` — geomeTRIC picks other primitives by atom number (cause 4); the printed bands
  move 5–31 cm⁻¹. This m05 path builds from the order it is given; the product (aromir, m08) first puts the atoms in canonical order,
  which is why aromir's listing record is smaller (2.61 without a linear group).
- **Mirror, every molecule but benzene:** `pfeat` and `psin` — signed pair features and primitive sines (causes 2 and 3).
- **Rotation, only the linear group:** benzonitrile's LinearAngle axes from the laboratory frame (cause 1); every other molecule 0.000.
- **Tie swaps:** pass for most; biphenyl, nitrophenanthrene and benzonitrile fail on `pfeat`/`psin` or primitives (cause 5).
- **Diphenylacetylene:** its stored folder alone already gives ΔH up to 1e17 hartree/bohr² — `np.linalg.pinv(B)` keeps the null value
  7.6e-9 that its linear angles let in (`dpa_check.log`; TASKS 236: fixed in aromir 8a0afa7, m05 still on numpy's default cutoff).
  Its row reads TASKS 236, not the presentation.

## After the independent review — the baseline is `gate_v15_r4` (06 Dec, 17:12)

Three review rounds (10 findings, 0 open; merged into master as c012e5cd) changed what the gate judges, so the table above (run
`invariance_gate_v15`) is superseded by `gate_v15_r4.md` / `.json`: `psin` is covariant (s_p) and no longer fails; the head's low-level
triple (F_pq, F_pp, F_qq) is judged in the orientation the head reads it (`x_low`, from `rungC_hybrid.head_low_inputs`), which names the
cause of every tie swap that moved bands (pairs arriving reversed); inputs are compared over the matched primitives, rows match by
direction and length, and an even primitive's turned row is a failure (only the LinearAngle rows of benzonitrile and diphenylacetylene,
in listings). The printed band changes are the same as above. In r4 no presentation moves a band by more than 0.01 cm⁻¹ while every
input passes, and B agrees to 3.6e-5 wherever its primitives match. `gate_v15_r2`/`_r3` are intermediate records of the same day.

## The product's path — aromir's gate, `aromir_gate_v15` (06 Dec, 17:42)

aromir's `scripts/invariance_gate.py` (branch invariance-gate, commit 2fc3a2e, before its review) on the same eleven molecules with the
bundled v1.5 release networks: each molecule first in aromir's canonical order, then every presentation the own-spread check tries
(rotations 8, mirror image 2, swaps of equivalent atoms, canonical listings); the gauge and tolerances are m05's. 52 s, 445 MB peak.
**FAIL**, as expected. Seed mean / worst seed, cm⁻¹:

| molecule | rotation | mirror | swaps |
|---|---|---|---|
| benzonitrile | 4.51 / 5.49 | 0.38 / 0.88 | 1.14 / 1.27 |
| diphenylacetylene | 8.53 / 16.8 | 3.54 / 6.79 | 6.24 / 8.32 |
| 9-methylanthracene | 0.000 | 1.13 / 31.9 | 1.20 / 31.9 |
| diphenyl ether | 0.000 | 5.88 / 6.46 | 2.73 / 3.24 |
| 2-F-benzotrifluoride | 0.000 | 0.24 / 0.48 | 0.004 / 0.016 |
| biphenyl | 0.000 | 1.09 / 1.85 | 2.60 / 2.75 |
| nitrophenanthrene | 0.000 | 0.52 / 1.39 | — (no swap) |
| 2-methylnaphthalene | 0.000 | 0.35 / 0.49 | 0.03 / 0.06 |
| 1-methylnaphthalene | 0.000 | 0.24 / 0.57 | 0.01 / 0.03 |
| benzene | 0.000 | 0.02 / 0.07 | 0.24 / 0.49 |
| thiazole-5-carbaldehyde (control) | 0.000 | 0.90 / 1.93 | — (no ties) |

**What fails, by input:**
- **Rotation:** only the two linear groups, on `primitives_unmatched` (LinearAngle axes from the laboratory frame, cause 1).
- **Mirror:** every molecule on `pair_features` and `pair_force_constants` (signed features, cause 2); benzene on `pair_features` only.
- **Swaps:** the methylnaphthalenes and 2-F-benzotrifluoride on `pair_force_constants` alone (pairs arriving reversed, cause 5); the
  others also on primitives and atom force constants.
- **Listings:** no rows — after the canonical order every canonical listing coincides with a swap or the identity.
- 9-methylanthracene's 31.9 is one seed; diphenylacetylene's rotation row is the linear angles, not TASKS 236 (fixed in aromir).

### After aromir's independent review — the baseline is `aromir_gate_v15_r4` (06 Dec, 18:21)

Three review rounds on aromir's branch (commits 4af0dfd, 8bbf213, b6805a3; 19 findings answered, one rule of round two withdrawn in
round three). What changed in what the gate judges: the record names each seed's tensor hash (it kept only the seed names); a NaN input
or band fails; a pair listed twice fails; only building and correcting may refuse a presentation; the inputs are built as the release's
networks read them — v1.5 has no parity-odd factor, so parities and sines are not judged, and a turned row shows through the signed
F_pq and pair features (where both are zero by symmetry, as for a planar molecule's mirror image, the bands judge, and they are provably
the same there). The table of `aromir_gate_v15_r4.md` is identical, byte for byte, to the first run's above; `_r2` (first fixes) and
`_r3` (a stricter counted rule, withdrawn: it named `rows_turned_without_parity` on every mirror image) are intermediate records.
