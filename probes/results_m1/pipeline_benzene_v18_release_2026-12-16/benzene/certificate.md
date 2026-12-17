# Certificate — benzene · pipeline 0.15 · 2026-12-16 11:24

<!-- delivery 2 -->

benzene: the infrared spectrum of ΔH-network v1.8 (3 seeds) — B3LYP/6-31G* corrected toward ωB97X/6-31G*. The spectrum is made by the release networks of version 1.8, trained on the 1253 labelled entries of their training pool, hold-outs (a) and (b) included: each of the 3 networks is fitted on a random 85 % of the molecules and stopped on the other 15 %, a different 15 % per seed, so not every molecule is fitted by every network (with 3 networks about 0.15³ ≈ 0.3 % by none). Its error bars were measured on the measurement networks of the same version — the same recipe trained without the hold-out molecules — on molecules those networks never saw; the release networks themselves have seen the molecules of hold-outs (a) and (b), so they have no held-out error of their own. The error stated is the measurement networks' error of the corrected band positions of the seed-mean correction; the harmonic positions ω are licensed for ring-ip, CH-stretch, CH-oop, other (decision 65) where a band's own position moved by no more than the licence line in the 21 presentations tried (this molecule turned, mirrored or listed in another atom order), each band marked; at the coupled-cluster level not measured for this network version: the coupled-cluster reads (T3) were made on an earlier network (chain 34). Each band's own spread was measured for this molecule: the networks corrected it again in 21 other presentations (8 rotations, 2 mirror images, 11 swaps of equivalent atoms), and a band's spread is the furthest its position lay from the printed one in any of them: its distance from the printed presentation, not the range between presentations. The largest is 0.36 cm⁻¹, under a swap of equivalent atoms 8, and no band moved by more than the licence line. The scaled B3LYP spectrum is shown as the baseline only. This molecule and the ΔH network: in the release networks' training data: the error bars are not an out-of-sample error for this molecule; expect it to be smaller.

**Positions.** Each band is printed at its best estimate — the anharmonic position ν = ω + Δ_anh for 28 of 30 bands (Δ_anh from the model x2* on the molecule's GFN2-xTB force field; for 1 of them the step's error is not measured for that kind of mode, and no bar is printed), the harmonic position ω for the other 2, each with its reason; ω stands beside every ν; the licence (decision 65) is on the harmonic position ω against the DFT proxy (ωB97X); it says nothing about the anharmonic position ν; no licence is claimed for ν.

**What the bar is, and what ν's error is.** The bar beside a step is the step's error alone — the rms of Δ_anh against its B3LYP VPT2 label — and not the error of ν: ν carries ω's error too, the harmonic position's error against the DFT proxy (ωB97X), which is what the licence is about; neither of the two is an error against experiment.

**What the bars rest on.** The bars rest on 2 target molecules, coronene and tetracene, both hydrocarbons — target modes: CH-oop 22, other 23, ring-ip 56, CH-stretch 20; the step's rms per molecule, coronene / tetracene, in cm⁻¹: CH-oop 11.91 / 4.55; other 5.69 / 1.09; ring-ip 4.25 / 2.35; CH-stretch 6.92 / 5.67; coronene carries the larger error in every family. They are the best numbers there are and they are thin: nothing here says the step helps a molecule unlike the targets, and a bar is a family's rms, not a prediction interval for one band. The bars were measured with one stored force field per molecule; between two GFN2-xTB force fields of the same molecule the step itself also varies, by 1.7 cm⁻¹ on a C–H stretch pair in the one case measured (benzene, 17 Nov 2026), and the bars do not contain that.

## Molecule

- c1ccccc1, C6H6, 12 atoms (C, H); the network's training set spans 8–40 atoms: inside
- catalogue: listed as A_8448043181 (benzene, rung 5; website export catalog.json, molecules/A_8448043181.json); the export's B3LYP positions (psi4 1.11 (conda env qc, Windows), modules/05_support_predictor/corpus/molecules/A_8448043181/hessian_b3lyp.npz) lie within 22.9 cm⁻¹ of this run's; the corpus's analytic B3LYP Hessian (corpus/molecules/A_8448043181/hessian_b3lyp_analytic.npz), the route step 3 computes, within 0.0 cm⁻¹
- the ΔH network: in the release networks' training data: the error bars are not an out-of-sample error for this molecule; expect it to be smaller
- the anharmonic model x2* has this molecule in its training table (A_8448043181, one of 37): for this molecule the step's bar is not an out-of-sample error
- the ωB97X truth is in the corpus (corpus/molecules/A_8448043181/hessian_wb97x_analytic.npz, 30 bands): the network against it, spectrum overlap 0.997; positions paired by rank, rms 0.51 cm⁻¹ (both independent of the atom order)
- delivery 1 — first: harmonic, the anharmonic step is running: 2026-12-16 11:16:36, 24.5 s after the start; final by 2026-12-16 13:18, and if no later delivery stands here by then, this one is final
- delivery 2 — second: with the anharmonic positions: 2026-12-16 11:24:59, 527.1 s after the start

## Spectrum, band by band (ΔH-network v1.8, 3 seeds)

| best estimate (cm⁻¹) | printed | harmonic ω, network | Δ_anh | ± of Δ_anh, against its VPT2 label (measured, not licensed) | height (km/mol) | seeds' range of ω | B3LYP ω | baseline ω | family | ω licensed | own spread of ω (cm⁻¹), under | error of the corrected band positions of the seed-mean correction of ω on (a) / (b), cm⁻¹ | laboratory region | u_band (cm⁻¹) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 425.5 | harmonic ω | 425.5 | — | — | 0.0 | 425.3–425.9 | 415.4 | 406.7 | other | yes | 0.00, rotation 6 | 2.35 / 1.85 | low / skeletal | 16.05 |
| 425.5 | harmonic ω | 425.5 | — | — | 0.0 | 425.3–425.9 | 415.4 | 406.7 | other | yes | 0.00, rotation 6 | 2.35 / 1.85 | low / skeletal | 16.05 |
| 619.1 | anharmonic ν | 625.4 | -6.3 | 3.84 | 0.0 | 625.2–625.4 | 621.9 | 608.8 | other | yes | 0.04, a swap of equivalent atoms 4 | 2.35 / 1.85 | low / skeletal | 16.05 |
| 619.1 | anharmonic ν | 625.4 | -6.3 | 3.84 | 0.0 | 625.2–625.5 | 621.9 | 608.8 | other | yes | 0.04, a swap of equivalent atoms 5 | 2.35 / 1.85 | low / skeletal | 16.05 |
| 689.6 | anharmonic ν | 698.9 | -9.3 | 8.38 | 77.57 | 697.8–699.9 | 694.9 | 680.3 | CH-oop | yes | 0.00, the mirror image, rotated | 1.21 / 0.85 | CH-oop (10.5-15 um; benzene nu11 at 673 included) | 5.22 |
| 722.3 | anharmonic ν | 733.6 | -11.3 | not measured | 0.0 | 732.6–734.4 | 717.9 | 702.8 | other | yes | 0.00, rotation 2 | 2.35 / 1.85 | CH-oop (10.5-15 um; benzene nu11 at 673 included) | 5.22 |
| 874.6 | anharmonic ν | 882.9 | -8.3 | 8.38 | 0.0 | 882.4–883.6 | 864.9 | 846.7 | CH-oop | yes | 0.00, the mirror image, rotated | 1.21 / 0.85 | CH-oop (10.5-15 um; benzene nu11 at 673 included) | 5.22 |
| 874.6 | anharmonic ν | 882.9 | -8.3 | 8.38 | 0.0 | 882.4–883.6 | 864.9 | 846.7 | CH-oop | yes | 0.00, the mirror image, rotated | 1.21 / 0.85 | CH-oop (10.5-15 um; benzene nu11 at 673 included) | 5.22 |
| 989.0 | anharmonic ν | 1000.6 | -11.6 | 8.38 | 0.0 | 1000.1–1001.0 | 969.3 | 948.9 | CH-oop | yes | 0.00, rotation 4 | 1.21 / 0.85 | ring / CH-ip (9-10.5 um) | 12.7 |
| 989.0 | anharmonic ν | 1000.6 | -11.6 | 8.38 | 0.0 | 1000.1–1001.0 | 969.3 | 948.9 | CH-oop | yes | 0.00, rotation 5 | 1.21 / 0.85 | ring / CH-ip (9-10.5 um) | 12.7 |
| 1011.0 | anharmonic ν | 1024.9 | -13.9 | 3.37 | 0.0 | 1024.8–1025.0 | 1019.8 | 998.4 | ring-ip | yes | 0.00, rotation 6 | 0.76 / 0.91 | ring / CH-ip (9-10.5 um) | 12.7 |
| 1017.2 | anharmonic ν | 1032.9 | -15.7 | 3.37 | 0.0 | 1032.7–1033.1 | 1020.0 | 998.6 | ring-ip | yes | 0.00, rotation 1 | 0.76 / 0.91 | ring / CH-ip (9-10.5 um) | 12.7 |
| 1022.5 | anharmonic ν | 1037.7 | -15.2 | 8.38 | 0.0 | 1036.7–1038.5 | 1011.0 | 989.8 | CH-oop | yes | 0.00, rotation 4 | 1.21 / 0.85 | ring / CH-ip (9-10.5 um) | 12.7 |
| 1062.6 | anharmonic ν | 1078.5 | -15.9 | 3.37 | 3.52 | 1078.4–1078.5 | 1068.8 | 1046.4 | ring-ip | yes | 0.18, a swap of equivalent atoms 5 | 0.76 / 0.91 | ring / CH-ip (9-10.5 um) | 12.7 |
| 1062.7 | anharmonic ν | 1078.6 | -15.9 | 3.37 | 3.52 | 1078.5–1078.7 | 1068.8 | 1046.4 | ring-ip | yes | 0.18, a swap of equivalent atoms 5 | 0.76 / 0.91 | ring / CH-ip (9-10.5 um) | 12.7 |
| 1162.8 | anharmonic ν | 1174.8 | -12.0 | 3.37 | 0.0 | 1174.3–1175.6 | 1185.5 | 1148.7 | ring-ip | yes | 0.00, rotation 5 | 0.76 / 0.91 | CH-ip-bend (8.6 um) | 32.24 |
| 1196.4 | anharmonic ν | 1210.6 | -14.2 | 3.37 | 0.0 | 1210.2–1210.9 | 1207.7 | 1170.3 | ring-ip | yes | 0.09, a swap of equivalent atoms 4 | 0.76 / 0.91 | CH-ip-bend (8.6 um) | 32.24 |
| 1196.5 | anharmonic ν | 1210.7 | -14.2 | 3.37 | 0.0 | 1210.4–1211.3 | 1207.7 | 1170.3 | ring-ip | yes | 0.09, a swap of equivalent atoms 4 | 0.76 / 0.91 | CH-ip-bend (8.6 um) | 32.24 |
| 1299.5 | anharmonic ν | 1325.0 | -25.5 | 3.37 | 0.0 | 1324.3–1325.4 | 1355.6 | 1313.6 | ring-ip | yes | 0.00, the mirror image, rotated | 0.76 / 0.91 | CC-stretch/CH-ip (7.7 um) | 14.61 |
| 1365.1 | anharmonic ν | 1389.3 | -24.2 | 3.37 | 0.0 | 1388.9–1390.1 | 1387.1 | 1344.1 | ring-ip | yes | 0.00, rotation 3 | 0.76 / 0.91 | CC-stretch/CH-ip (7.7 um) | 14.61 |
| 1511.0 | anharmonic ν | 1540.7 | -29.7 | 3.37 | 6.24 | 1540.6–1540.7 | 1531.1 | 1483.6 | ring-ip | yes | 0.36, a swap of equivalent atoms 8 | 0.76 / 0.91 | CC-stretch (6.2 um) | 21.14 |
| 1511.3 | anharmonic ν | 1541.0 | -29.7 | 3.37 | 6.25 | 1540.7–1541.2 | 1531.1 | 1483.6 | ring-ip | yes | 0.36, a swap of equivalent atoms 9 | 0.76 / 0.91 | CC-stretch (6.2 um) | 21.14 |
| 1650.5 | anharmonic ν | 1689.1 | -38.6 | 3.37 | 0.0 | 1688.8–1689.3 | 1655.3 | 1604.0 | ring-ip | yes | 0.04, a swap of equivalent atoms 10 | 0.76 / 0.91 | overtone / combination region | 15.27 |
| 1650.6 | anharmonic ν | 1689.2 | -38.6 | 3.37 | 0.0 | 1688.8–1689.4 | 1655.3 | 1604.0 | ring-ip | yes | 0.04, a swap of equivalent atoms 4 | 0.76 / 0.91 | overtone / combination region | 15.27 |
| 3071.0 | anharmonic ν | 3217.2 | -146.2 | 6.21 | 0.0 | 3216.9–3217.7 | 3174.0 | 3047.0 | CH-stretch | yes | 0.00, the mirror image, rotated | 0.85 / 1.66 | CH-stretch | 8.34 |
| 3089.7 | anharmonic ν | 3226.5 | -136.8 | 6.21 | 0.0 | 3226.2–3227.0 | 3183.7 | 3056.4 | CH-stretch | yes | 0.01, a swap of equivalent atoms 10 | 0.85 / 1.66 | CH-stretch | 8.34 |
| 3089.7 | anharmonic ν | 3226.5 | -136.8 | 6.21 | 0.0 | 3226.2–3227.0 | 3183.7 | 3056.4 | CH-stretch | yes | 0.01, a swap of equivalent atoms 3 | 0.85 / 1.66 | CH-stretch | 8.34 |
| 3110.4 | anharmonic ν | 3242.1 | -131.7 | 6.21 | 51.96 | 3241.9–3242.3 | 3199.4 | 3071.4 | CH-stretch | yes | 0.00, a swap of equivalent atoms 5 | 0.85 / 1.66 | CH-stretch | 8.34 |
| 3110.4 | anharmonic ν | 3242.1 | -131.7 | 6.21 | 51.97 | 3241.9–3242.3 | 3199.4 | 3071.4 | CH-stretch | yes | 0.00, a swap of equivalent atoms 2 | 0.85 / 1.66 | CH-stretch | 8.34 |
| 3116.0 | anharmonic ν | 3252.8 | -136.8 | 6.21 | 0.0 | 3252.4–3253.2 | 3210.1 | 3081.7 | CH-stretch | yes | 0.00, the mirror image, rotated | 0.85 / 1.66 | CH-stretch | 8.34 |

*Licence caveat: other on hold-out (a) rests on 8 molecules: the 95 % interval of a bootstrap over molecules is 1.21–3.46 cm⁻¹ and crosses the line (87 % of the resamples lie under it).*

Which position each band is printed at (the licence (decision 65) is on the harmonic position ω against the DFT proxy (ωB97X); it says nothing about the anharmonic position ν):

- harmonic position, no anharmonic step: no model was measured for this family in this range — 2 band(s): 425.5, 425.5 cm⁻¹
- anharmonic estimate ν = ω + Δ_anh; the step's error is ± 3.84 cm⁻¹ (rms of Δ_anh against its VPT2 label, family other); no licence is claimed for ν — 2 band(s): 619.1, 619.1 cm⁻¹
- anharmonic estimate ν = ω + Δ_anh; the step's error is ± 8.38 cm⁻¹ (rms of Δ_anh against its VPT2 label, family CH-oop); no licence is claimed for ν — 6 band(s): 689.6, 874.6, 874.6, 989.0, 989.0, 1022.5 cm⁻¹
- anharmonic estimate ν = ω + Δ_anh, printed without an error bar: the step's error is not measured for this kind of mode (family 'other' with an out-of-plane share of 0.8 or more); no licence is claimed for ν — 1 band(s): 722.3 cm⁻¹
- anharmonic estimate ν = ω + Δ_anh; the step's error is ± 3.37 cm⁻¹ (rms of Δ_anh against its VPT2 label, family ring-ip); no licence is claimed for ν — 13 band(s): 1011.0, 1017.2, 1062.6, 1062.7, 1162.8, 1196.4, 1196.5, 1299.5, 1365.1, 1511.0, 1511.3, 1650.5, 1650.6 cm⁻¹
- anharmonic estimate ν = ω + Δ_anh; the step's error is ± 6.21 cm⁻¹ (rms of Δ_anh against its VPT2 label, family CH-stretch); no licence is claimed for ν — 6 band(s): 3071.0, 3089.7, 3089.7, 3110.4, 3110.4, 3116.0 cm⁻¹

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

- Asus18 (laptop): 507 s = 8 min, € 0.00 ex VAT (corpus ledger machine column 'Asus18'); steps reuse 0.8 s, correction_and_spectra 1.3 s, own_spread 13.0 s, anharmonic 492.0 s

## Provenance

- result C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline\probes\results_m1\pipeline_benzene_v18_release_2026-12-16\benzene; run at commit 4f9b7e07 (uncommitted changes: yes); certificate at 4f9b7e07
- steps 2–3 taken from the corpus folder C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline\modules\05_support_predictor\corpus\molecules\A_8448043181
- deck 9e27bf8e934893f3; low level null; host Asus18
- models: E7_rungC_v18_c07_release_model_n1253_seed0.pt (carried, sha16 99a55778e1c6e367); E7_rungC_v18_c07_release_model_n1253_seed1.pt (carried, sha16 8c8c750c490fe54d); E7_rungC_v18_c07_release_model_n1253_seed2.pt (carried, sha16 47d81a7da3e587f1)
- own spread: 8 rotations, 2 mirror images, 11 swaps of equivalent atoms, drawn with the seed 7 under RDKit 2026.03.6; each presentation is in certificate.json (own_spread: a rotation's matrix, a swap's or a listing's atom order)
- the models above are release networks, trained on the 1253 labelled entries of their training pool: each of the 3 networks is fitted on a random 85 % of the molecules and stopped on the other 15 %, a different 15 % per seed, so not every molecule is fitted by every network (with 3 networks about 0.15³ ≈ 0.3 % by none); the error bars are those of the measurement networks: E7_rungC_v18_c07_model_n1196_seed0.pt (sha16 1c9fe155d82a1983); E7_rungC_v18_c07_model_n1196_seed1.pt (sha16 5959bb30b9eb77b5); E7_rungC_v18_c07_model_n1196_seed2.pt (sha16 454a4be2fb8a79c7)
