# Rung C (equivariant ΔH, C1 from scratch) — out/v16/smoke_v16 (2026-12-08 21:07) — SMOKE, not a result

recipe: lr 0.000489 (cosine schedule), epochs 6, loss registered, aux weight 1.0, internal term both, output scale rms, inner validation 0.15, patience 300; pool layers A,A2,B,P3,P3c; sum aggregation; hybrid head + SQM α + rung B pair features + sign carrier (ΔF_pq = F_low,pq · h on sign pairs); pattern f; primitives canonical, dihedrals cos, linear reference molecule, sign-free pair features

| n | seed | hold-out | ring couplings | zero | ratio | corrected ω | zero ω | ΔH residual ratio | s |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 0 | (a) | 1.92 | 3.04 | 0.63 | 9.78 | 23.80 | 0.443 | 5 |
| 5 | 0 | (b) | 2.97 | 3.94 | 0.75 | 8.75 | 22.75 | 0.559 | 5 |

wall 49 s; read-out keys: ['block_median_rule_rms', 'block_rms', 'corrected_freq_rms', 'corrected_freq_rms_zero_rule', 'coupling_ratio', 'coupling_rms', 'coupling_zero_rms', 'dH_residual_ratio', 'diag_rms', 'duschinsky_overlap_median', 'duschinsky_overlap_p10']
