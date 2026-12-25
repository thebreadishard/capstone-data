# Rung C (equivariant ΔH, C1 from scratch) — out/split_smoke_2026-12-24/E7_rungC_splitsmoke_seed0 (2026-12-24 04:29)

recipe: lr 0.000489 (cosine schedule), epochs 6, loss registered, aux weight 1.0, internal term both, output scale rms, validation and training molecules from the frozen split split, patience 6; sum aggregation; hybrid head + SQM α + rung B pair features + sign carrier (ΔF_pq = F_low,pq · h on sign pairs); pattern f; primitives canonical_spatial, dihedrals cos, linear reference molecule, sign-free pair features, a phosphorus slot

| n | seed | hold-out | ring couplings | zero | ratio | corrected ω | zero ω | ΔH residual ratio | s |
|---|---|---|---|---|---|---|---|---|---|

wall 767 s; no test molecule read (frozen split)
