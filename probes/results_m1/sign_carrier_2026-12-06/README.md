# A sign carrier for the head (TASKS 349 step 2, 06 Dec 2026)

Every primitive's Wilson B row has a sign by convention: a reflection turns the parity-odd rows, the linear bend's reference
(`../linear_reference_2026-12-06/`) turns both its bends' rows where a near-symmetry leaves its sign to optimiser noise, an
out-of-plane coordinate's sign follows its atoms' order. The label ΔF_pq = (B⁺ᵀ ΔH B⁺)_pq turns with σ_p σ_q. A head that reads
only sign-free inputs can follow that only as ΔF_pq = carrier_pq · h(sign-free inputs), with a carrier that turns the same way.

**Scan** (`carrier_scan.py`, run spec `sign_carrier_scan`, about 9 min): all 1,362 corpus molecules, pattern f, carried primitives,
labels as the trainer reads them (analytic pair where present). 8,085,544 off-diagonal pairs; RMS F_low 1.11e-2, Wilson G
(B M⁻¹ Bᵀ) 3.91e-2, label 8.04e-4 (a.u.).

| carrier small (|c| / RMS below) | 1e-3 | 1e-2 | 1e-1 |
|---|---|---|---|
| F_low,pq: label share there | 0.07 % | 0.54 % | 3.8 % |
| (share of pairs) | 27.8 % | 48.5 % | 79.0 % |
| G_pq: label share there | 41.5 % | 43.4 % | 49.0 % |
| both small: label share | 0.06 % | 0.41 % | 2.8 % |

The multiplier a head would need, |ΔF / F_low|: median 0.25, 90 % 7.9, 99 % 124; pairs where it exceeds 1 carry 14 % of the
label's square sum, above 10 1.5 %.

**Read.** F_low,pq is a usable carrier: where it vanishes, mostly by symmetry, the label is nearly zero too (0.54 % of the label's
square sum below 1 % of its RMS). G is not: it is zero for every pair that shares no atom, which hold 42 % of the label. Adding G
to F_low gains little (0.54 → 0.41 %). Not known: how much accuracy a head of the form ΔF = F_low · h loses or gains in training;
that needs a training read.
