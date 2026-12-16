# Certificate — furan · pipeline 0.15 · 2026-12-15 13:02

<!-- delivery 1 -->

furan: the infrared spectrum of ΔH-network v1.8 (3 seeds) — B3LYP/6-31G* corrected toward ωB97X/6-31G*. The spectrum is made by the release networks of version 1.8, trained on the 1253 labelled entries of their training pool, hold-outs (a) and (b) included: each of the 3 networks is fitted on a random 85 % of the molecules and stopped on the other 15 %, a different 15 % per seed, so not every molecule is fitted by every network (with 3 networks about 0.15³ ≈ 0.3 % by none). Its error bars were measured on the measurement networks of the same version — the same recipe trained without the hold-out molecules — on molecules those networks never saw; the release networks themselves have seen the molecules of hold-outs (a) and (b), so they have no held-out error of their own. The error stated is the measurement networks' error of the corrected band positions of the seed-mean correction; the harmonic positions ω are licensed for ring-ip, CH-stretch, CH-oop, other (decision 65) where a band's own position moved by no more than the licence line in the 11 presentations tried (this molecule turned, mirrored or listed in another atom order), each band marked; at the coupled-cluster level not measured for this network version: the coupled-cluster reads (T3) were made on an earlier network (chain 34). Each band's own spread was measured for this molecule: the networks corrected it again in 11 other presentations (8 rotations, 2 mirror images, 1 swap of equivalent atoms), and a band's spread is the furthest its position lay from the printed one in any of them: its distance from the printed presentation, not the range between presentations. The largest is 0.00 cm⁻¹, under rotation 7, and no band moved by more than the licence line. The scaled B3LYP spectrum is shown as the baseline only. This molecule and the ΔH network: not in the catalogue: the network has not seen it.

**Positions.** Positions are harmonic (ω): the anharmonic step was not applied — the step exists and was not run: it is off unless the run names a time budget, and `--anharmonic-minutes 120` switches it on.

## Molecule

- c1ccoc1, C4H4O, 9 atoms (C, H, O); the network's training set spans 8–40 atoms: inside
- catalogue: not listed
- the ΔH network: not in the catalogue: the network has not seen it
- delivery 1 — only: harmonic, the anharmonic step is switched off: 2026-12-15 13:02:36, 341.6 s after the start

## Spectrum, band by band (ΔH-network v1.8, 3 seeds)

| best estimate (cm⁻¹) | printed | harmonic ω, network | Δ_anh | ± of Δ_anh, against its VPT2 label (measured, not licensed) | height (km/mol) | seeds' range of ω | B3LYP ω | baseline ω | family | ω licensed | own spread of ω (cm⁻¹), under | error of the corrected band positions of the seed-mean correction of ω on (a) / (b), cm⁻¹ | laboratory region | u_band (cm⁻¹) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 626.3 | harmonic ω | 626.3 | — | — | 0.0 | 624.7–627.6 | 614.1 | 601.2 | other | yes | 0.00, rotation 4 | 2.35 / 1.85 | low / skeletal | 16.12 |
| 635.9 | harmonic ω | 635.9 | — | — | 20.53 | 635.2–636.7 | 623.4 | 610.3 | other | yes | 0.00, rotation 4 | 2.35 / 1.85 | low / skeletal | 16.12 |
| 763.8 | harmonic ω | 763.8 | — | — | 0.0 | 760.4–766.6 | 722.9 | 707.7 | CH-oop | yes | 0.00, rotation 7 | 1.21 / 0.85 | CH-oop (10.5-15 um; benzene nu11 at 673 included) | 9.61 |
| 774.2 | harmonic ω | 774.2 | — | — | 77.58 | 772.0–775.9 | 758.1 | 742.2 | CH-oop | yes | 0.00, rotation 3 | 1.21 / 0.85 | CH-oop (10.5-15 um; benzene nu11 at 673 included) | 9.61 |
| 867.5 | harmonic ω | 867.5 | — | — | 0.02 | 863.3–872.5 | 831.2 | 813.7 | CH-oop | yes | 0.00, rotation 7 | 1.21 / 0.85 | CH-oop (10.5-15 um; benzene nu11 at 673 included) | 9.61 |
| 892.1 | harmonic ω | 892.1 | — | — | 15.12 | 891.7–892.5 | 885.8 | 867.2 | other | yes | 0.00, rotation 4 | 2.35 / 1.85 | CH-oop (10.5-15 um; benzene nu11 at 673 included) | 9.61 |
| 894.5 | harmonic ω | 894.5 | — | — | 0.34 | 893.7–895.6 | 890.9 | 872.2 | other | yes | 0.00, rotation 4 | 2.35 / 1.85 | CH-oop (10.5-15 um; benzene nu11 at 673 included) | 9.61 |
| 906.4 | harmonic ω | 906.4 | — | — | 0.0 | 902.4–909.5 | 872.7 | 854.4 | CH-oop | yes | 0.00, rotation 3 | 1.21 / 0.85 | CH-oop (10.5-15 um; benzene nu11 at 673 included) | 9.61 |
| 1033.4 | harmonic ω | 1033.4 | — | — | 37.5 | 1032.4–1034.4 | 1024.0 | 1002.5 | ring-ip | yes | 0.00, the mirror image, rotated | 0.76 / 0.91 | ring / CH-ip (9-10.5 um) | 15.87 |
| 1082.7 | harmonic ω | 1082.7 | — | — | 1.64 | 1082.2–1083.0 | 1073.2 | 1050.7 | ring-ip | yes | 0.00, the mirror image, rotated | 0.76 / 0.91 | ring / CH-ip (9-10.5 um) | 15.87 |
| 1105.0 | harmonic ω | 1105.0 | — | — | 12.11 | 1104.7–1105.4 | 1099.4 | 1076.3 | ring-ip | yes | 0.00, rotation 1 | 0.76 / 0.91 | CH-ip-bend (8.6 um) | 8.64 |
| 1182.5 | harmonic ω | 1182.5 | — | — | 0.54 | 1182.2–1182.6 | 1175.4 | 1139.0 | ring-ip | yes | 0.00, rotation 1 | 0.76 / 0.91 | CH-ip-bend (8.6 um) | 8.64 |
| 1234.4 | harmonic ω | 1234.4 | — | — | 17.37 | 1234.0–1235.1 | 1222.0 | 1184.1 | ring-ip | yes | 0.00, rotation 1 | 0.76 / 0.91 | CH-ip-bend (8.6 um) | 8.64 |
| 1301.3 | harmonic ω | 1301.3 | — | — | 0.43 | 1300.2–1302.2 | 1299.2 | 1258.9 | ring-ip | yes | 0.00, rotation 1 | 0.76 / 0.91 | CC-stretch/CH-ip (7.7 um) | 15.87 |
| 1455.5 | harmonic ω | 1455.5 | — | — | 2.5 | 1454.7–1456.7 | 1432.9 | 1388.5 | ring-ip | yes | 0.00, rotation 1 | 0.76 / 0.91 | CC-stretch/CH-ip (7.7 um) | 15.87 |
| 1550.0 | harmonic ω | 1550.0 | — | — | 20.06 | 1548.6–1551.2 | 1529.8 | 1482.4 | ring-ip | yes | 0.00, rotation 6 | 0.76 / 0.91 | CC-stretch (6.2 um) | 16.09 |
| 1638.1 | harmonic ω | 1638.1 | — | — | 0.49 | 1637.6–1638.4 | 1614.8 | 1564.7 | ring-ip | yes | 0.00, rotation 5 | 0.76 / 0.91 | CC-stretch (6.2 um) | 16.09 |
| 3302.6 | harmonic ω | 3302.6 | — | — | 2.97 | 3301.3–3303.4 | 3263.5 | 3133.0 | CH-stretch | yes | 0.00, rotation 6 | 0.85 / 1.66 | above 3200 | 16.05 |
| 3314.0 | harmonic ω | 3314.0 | — | — | 2.0 | 3312.7–3314.7 | 3274.4 | 3143.4 | CH-stretch | yes | 0.00, rotation 4 | 0.85 / 1.66 | above 3200 | 16.05 |
| 3338.7 | harmonic ω | 3338.7 | — | — | 3.04 | 3337.1–3340.9 | 3299.8 | 3167.8 | CH-stretch | yes | 0.00, rotation 8 | 0.85 / 1.66 | above 3200 | 16.05 |
| 3344.6 | harmonic ω | 3344.6 | — | — | 0.02 | 3343.3–3346.7 | 3305.4 | 3173.2 | CH-stretch | yes | 0.00, rotation 8 | 0.85 / 1.66 | above 3200 | 16.05 |

*Licence caveat: other on hold-out (a) rests on 8 molecules: the 95 % interval of a bootstrap over molecules is 1.21–3.46 cm⁻¹ and crosses the line (87 % of the resamples lie under it).*

*Laboratory region and u_band:* modules/03_lab_scoreboard/build_lab_tables.py FAMILY_RULE (12 Sep 2026), read at the printed position.

## How well the network is known (its product-error record and its evaluation records)

Against ωB97X/6-31G* (the DFT proxy: the network's ΔH is trained on ωB97X − B3LYP Hessians); two quantities, each under its name.

The licence reads the error of the corrected band positions of the seed-mean correction (rms over the family's bands of the corrected band position's error against the higher level (cm⁻¹): the seeds' mean ΔH added to the B3LYP Hessian and diagonalised, each corrected band paired to its higher-level band by mode overlap and counted in the family of its B3LYP partner — what the pipeline prints; with the 95 % interval of a bootstrap over whole molecules).

| family | (a), 8 molecules | (b), 40 molecules | line |
|---|---|---|---|
| ring-ip | 0.76 (95 % interval over molecules 0.54–1.0; 199 bands) | 0.91 (95 % interval over molecules 0.8–1.01; 1194 bands) | 3 |
| CH-stretch | 0.85 (95 % interval over molecules 0.35–1.36; 73 bands) | 1.66 (95 % interval over molecules 1.37–1.94; 410 bands) | 3 |
| CH-oop | 1.21 (95 % interval over molecules 0.79–1.66; 46 bands) | 0.85 (95 % interval over molecules 0.7–1.02; 84 bands) | 3 |
| other | 2.35 (95 % interval over molecules 1.21–3.46; 156 bands) | 1.85 (95 % interval over molecules 1.61–2.09; 1258 bands) | 3 |

Beside it the evaluation records' read-outs — the first-order diagonal error of each seed's correction, averaged over the seeds (each seed's value in brackets), which the licence read until 16 Nov 2026 — and the coupling ratio; targets: 3 cm⁻¹ per family — decision 53's line for ring-ip, CH-oop and 'other', every family's under decision 65 (the licence) — and the coupling ratio ≤ 0.25 of chain 35's T1 line (probes/chain35_read.py).

| read-out | (a), 8 molecules | (b), 40 molecules | target |
|---|---|---|---|
| ring-ip | 1.08 (0.89, 1.17, 1.17) | 1.3 (1.11, 1.36, 1.42) | 3.0 |
| CH-stretch | 0.99 (1.43, 1.0, 0.54) | 2.01 (2.52, 1.94, 1.55) | 3.0 |
| CH-oop | 1.48 (1.21, 1.71, 1.53) | 1.03 (1.1, 1.02, 0.99) | 3.0 |
| other | 3.71 (4.07, 2.45, 4.61) | 2.86 (2.8, 2.51, 3.27) | 3.0 |
| coupling_ratio | 0.095 (0.095, 0.101, 0.09) | 0.141 (0.14, 0.151, 0.132) | 0.25 |

| spectral shape | (a), 8 with an APT | (b), 31 with an APT |
|---|---|---|
| overlap, uncorrected → corrected | 0.277 → 0.981 | 0.366 → 0.979 |
| height error, uncorrected → corrected | 0.226 → 0.078 | 0.508 → 0.177 |

*Read-outs:* rms over the family's B3LYP modes of the first-order diagonal error of a seed's ΔH against the higher level, per seed, and the seeds' mean (cm⁻¹); families by module 05's rule (m05/learning_curve_layerA.molecule_features).
*Hold-outs:* hold-out (a) on its eight molecules never trained on in any version (the set fixed on 30 Oct 2026): eight layer-A molecules held out on 19 Sep 2026; this version's training left out the twins of the hold-out molecules, so the other two, 2-naphthoic acid and benzonitrile, are clean too, and the eight are kept for comparability with v1.3; hold-out (b): every substituted molecule of two scaffold cores, frozen on 8 Oct 2026 — scaffolds the measurement networks never saw. *Coupled cluster:* not measured for this network version: the coupled-cluster reads (T3) were made on an earlier network (chain 34).
*Sources:* E7_rungC_v18_c07_eval_v18_seed0.json; E7_rungC_v18_c07_eval_v18_seed1.json; E7_rungC_v18_c07_eval_v18_seed2.json; E7_rungC_v18_c07_a8read_seed0.json; E7_rungC_v18_c07_a8read_seed1.json; E7_rungC_v18_c07_a8read_seed2.json; E7_rungC_v18_c07_product_error.json.

*Licence:* licensed at the DFT proxy: ring-ip (0.76 / 0.91), CH-stretch (0.85 / 1.66), CH-oop (1.21 / 0.85), other (2.35 / 1.85); not licensed: none — error of the corrected band positions of the seed-mean correction on hold-outs (a) / (b) in cm⁻¹ against 3 (decision 65 as amended on 16 Nov 2026); other on hold-out (a) rests on 8 molecules: the 95 % interval of a bootstrap over molecules is 1.21–3.46 cm⁻¹ and crosses the line (87 % of the resamples lie under it); the first-order diagonal error of each seed's correction, averaged over the seeds, which the licence read until then: ring-ip (1.08 / 1.3), CH-stretch (0.99 / 2.01), CH-oop (1.48 / 1.03), other (3.71 / 2.86); no coupled-cluster licence (README.md, decision 65 as amended on 16 Nov 2026).

## Cost

- Asus18 (laptop): 339 s = 6 min, € 0.00 ex VAT (corpus ledger machine column 'Asus18'); steps optimise 19.9 s, low_level 314.7 s, correction_and_spectra 1.0 s, own_spread 3.8 s

## Provenance

- result C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline\probes\results_m1\pipeline_v18_release_carry_2026-12-15\furan; run at commit a483f27d (uncommitted changes: yes); certificate at a483f27d
- deck 9e27bf8e934893f3; low level {"pyscf": "2.15.0", "pyscf_git": null, "numpy": "2.5.2", "python": "3.12.14", "sha256": {"analytic_hessians.py": "f9307fc95a2f", "apt.py": "abf342388bf1"}}; host Asus18
- models: E7_rungC_v18_c07_release_model_n1253_seed0.pt (carried, sha16 99a55778e1c6e367); E7_rungC_v18_c07_release_model_n1253_seed1.pt (carried, sha16 8c8c750c490fe54d); E7_rungC_v18_c07_release_model_n1253_seed2.pt (carried, sha16 47d81a7da3e587f1)
- own spread: 8 rotations, 2 mirror images, 1 swap of equivalent atoms, drawn with the seed 7 under RDKit 2026.03.6; each presentation is in certificate.json (own_spread: a rotation's matrix, a swap's or a listing's atom order)
- the models above are release networks, trained on the 1253 labelled entries of their training pool: each of the 3 networks is fitted on a random 85 % of the molecules and stopped on the other 15 %, a different 15 % per seed, so not every molecule is fitted by every network (with 3 networks about 0.15³ ≈ 0.3 % by none); the error bars are those of the measurement networks: E7_rungC_v18_c07_model_n1196_seed0.pt (sha16 1c9fe155d82a1983); E7_rungC_v18_c07_model_n1196_seed1.pt (sha16 5959bb30b9eb77b5); E7_rungC_v18_c07_model_n1196_seed2.pt (sha16 454a4be2fb8a79c7)
