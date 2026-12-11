# Invariance gate on v1.6 (10 Dec 2026)

Run `invariance_gate_v16` (`probes/runspecs/invariance_gate_v16.json`): `probes/invariance_gate.py` as merged on master, on v1.6's three
measurement networks (`out/v16/E7_rungC_v16_c07_model_n1196_seed{0,1,2}.pt`, chain v16_retrain, ended 10 Dec 07:30). Same eleven
molecules and presentations as v1.5's baseline `invariance_gate_2026-12-06/gate_v15_r4`. v1.6 has no release networks yet, so the
table's 'release seed mean' column reads nan; the measurement networks' numbers are in `gate_v16.json`.

**Verdict: FAIL** by the gate's rule (every judged input equal within 1e-4 and every printed band within 0.01 cm⁻¹, per seed and for
the seed mean). The control (thiazole-5-carbaldehyde, no graph ties) passes everything.

Largest band change, measurement networks, per seed (seed mean in brackets), against v1.5 per seed:

| presentation | v1.5 | v1.6 |
|---|---|---|
| rotation | 0 on all but benzonitrile 4.38, diphenylacetylene ~10¹² | 0.000 on all eleven |
| mirror | 0.33 – 8.78, diphenylacetylene ~10¹² | 0.000 on all eleven |
| listing | 5.9 – 45.4, diphenylacetylene ~10¹² | ≤ 0.038 on eight; 9-methylanthracene 0.434 (0.026), diphenylacetylene 1.631 (0.178), diphenyl ether 2.445 (2.009) |
| tie swap | 0 – 2.64, diphenylacetylene ~10¹² | ≤ 0.034 on eight; 9-methylanthracene 0.434, diphenylacetylene 1.624, diphenyl ether 2.445 (2.009) |

Every failing listing or tie names `x_low` among the inputs that differ; benzene and biphenyl add `F_int_gauge`, `pfeat`,
`primitives_unmatched` on some listings. Rotation and mirror, which v1.5 failed, pass. The open defect is in the listing-dependent
inputs; it moves a printed band by more than 0.1 cm⁻¹ only on diphenyl ether, diphenylacetylene and 9-methylanthracene.

Figures: `gate_compare.py` (session scratchpad) over `gate_v15_r4.json` and `gate_v16.json`; the table in `gate_v16.md`.
