# Certificate: c1ccccc1

c1ccccc1: the infrared spectrum of ΔH network v1.8 (3 seeds), B3LYP/6-31G* corrected towards ωB97X/6-31G* (the DFT proxy: the network's ΔH is trained on ωB97X − B3LYP Hessians). The spectrum is made by the release networks of version 1.8, trained on the 1253 labelled entries of their training pool, the test sets' molecules included (1199 distinct neutral molecules by SMILES and the radical cations of 50 molecules): each of the 3 networks is fitted on a random 85 % of the entries and stopped on the other 15 %, a different 15 % per seed, so not every entry is fitted by every network (with 3 networks about 0.15³ ≈ 0.3 % by none). Its error bars were measured on the measurement networks of the same version — the same recipe trained without the test sets' molecules — on molecules those networks never saw; the release networks themselves have seen the test sets' molecules, so they have no out-of-sample error of their own. Those molecules are test set (a): unseen molecules and test set (b): held-out scaffolds. Its positions are anharmonic where the anharmonic step applies — ν = ω + Δ_anh for 28 of 30 bands, Δ_anh from the model x2* on the molecule's GFN2-xTB force field — and that step is carried without a licence: no family's step reaches the licence line, so it is printed as the best estimate with its error bar as measured against its VPT2 label, CH-oop 8.38 cm⁻¹ (on 2 target molecules); other 3.84 cm⁻¹ (on 2 target molecules); ring-ip 3.37 cm⁻¹ (on 2 target molecules); CH-stretch 9.15 cm⁻¹ (pooled over 39 molecules and 304 modes by an amendment of the registration; the targets' bar was 6.21, and on benzonitrile the step's error was 17.76); the licence that follows is on the harmonic positions ω. 30 of 30 bands are licensed: a band is licensed when its family's error is within 3 cm⁻¹ on every test set (ring-ip, CH-stretch, CH-oop, other), the molecule lies inside the training sizes and holds no charge separation or aromatic ring size the training molecules lack, its low-level mode is real, the band is real for the seeds' mean and for every seed, its own position moved by no more than the licence line in the 21 presentations tried (this molecule turned, mirrored or listed in another atom order), and a band of a C–H family moves carbon-bound hydrogens. Each band's own spread was measured for this molecule: the networks corrected it again in 21 other presentations (8 rotations, 2 mirror images, 11 swaps of equivalent atoms), and a band's spread is the furthest its position lay from the printed one in any of them: its distance from the printed presentation, not the range between presentations. The largest is 0.36 cm⁻¹, under a swap of equivalent atoms 3, and no band moved by more than the licence line. 'other' is within the licence line on test set (a) at 2.36 cm⁻¹, on 8 molecules: resampling the test set's molecules puts the error between 1.21 and 3.46 cm⁻¹, and 13% of the resamples lie above the line. Coupled cluster: not measured for this network version. The errors are against ωB97X/6-31G*, not against experiment: a corrected position estimates that level's harmonic position, which for nearly all modes lies above the measured band, so compare a measured spectrum with the scaled B3LYP positions, printed beside each band as the baseline.

## Molecule

- C6H6, 12 atoms; the training set spans 8–40 atoms: inside
- in the release networks' training data: the error bars are not an out-of-sample error for this molecule; expect it to be smaller

## Spectrum, band by band (network v1.8, seeds 0, 1, 2)

| position (cm⁻¹) | harmonic ω | anharmonic step Δ_anh ± its bar | height (km/mol) | ω's range over seeds and mean | B3LYP | scaled B3LYP | family | ω licensed | family's measured error of ω on test set (a) / (b), cm⁻¹ | own spread of ω (cm⁻¹), under |
|---|---|---|---|---|---|---|---|---|---|---|
| 425.2 | 425.2 | harmonic: no model was measured for this family in this range | 0.0 | 425.0–425.5 | 415.1 | 406.3 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 2 |
| 425.2 | 425.2 | harmonic: no model was measured for this family in this range | 0.0 | 425.0–425.5 | 415.1 | 406.3 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 3 |
| 619.1 | 625.4 | -6.3 ± 3.84 | 0.0 | 625.2–625.4 | 621.9 | 608.8 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.04, a swap of equivalent atoms 8 |
| 619.1 | 625.4 | -6.3 ± 3.84 | 0.0 | 625.3–625.5 | 621.9 | 608.8 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.04, a swap of equivalent atoms 9 |
| 689.3 | 698.6 | -9.3 ± 8.38 | 77.54 | 697.6–699.6 | 694.6 | 680.0 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 8 |
| 722.2 | 733.5 | -11.3 (its error not measured) | 0.0 | 732.4–734.3 | 717.8 | 702.7 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 2 |
| 874.4 | 882.8 | -8.4 ± 8.38 | 0.0 | 882.2–883.5 | 864.7 | 846.6 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 3 |
| 874.4 | 882.8 | -8.4 ± 8.38 | 0.0 | 882.2–883.5 | 864.7 | 846.6 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 8 |
| 989.0 | 1000.6 | -11.6 ± 8.38 | 0.0 | 1000.1–1001.0 | 969.3 | 948.9 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 2 |
| 989.0 | 1000.6 | -11.6 ± 8.38 | 0.0 | 1000.1–1001.0 | 969.3 | 948.9 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 3 |
| 1011.1 | 1025.0 | -13.9 ± 3.37 | 0.0 | 1024.9–1025.0 | 1019.9 | 998.4 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 5 |
| 1017.8 | 1033.5 | -15.7 ± 3.37 | 0.0 | 1033.3–1033.7 | 1020.5 | 999.1 | ring-ip | yes | 0.76 / 0.91 | 0.00, a swap of equivalent atoms 9 |
| 1022.5 | 1037.7 | -15.2 ± 8.38 | 0.0 | 1036.7–1038.5 | 1011.0 | 989.7 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 3 |
| 1062.8 | 1078.7 | -15.9 ± 3.37 | 3.53 | 1078.7–1078.8 | 1069.1 | 1046.7 | ring-ip | yes | 0.76 / 0.91 | 0.19, a swap of equivalent atoms 9 |
| 1063.0 | 1078.9 | -15.9 ± 3.37 | 3.53 | 1078.8–1079.0 | 1069.1 | 1046.7 | ring-ip | yes | 0.76 / 0.91 | 0.19, a swap of equivalent atoms 9 |
| 1163.1 | 1175.1 | -12.0 ± 3.37 | 0.0 | 1174.5–1175.9 | 1185.7 | 1148.9 | ring-ip | yes | 0.76 / 0.91 | 0.00, the mirror image, rotated |
| 1196.5 | 1210.7 | -14.2 ± 3.37 | 0.0 | 1210.3–1211.1 | 1207.9 | 1170.4 | ring-ip | yes | 0.76 / 0.91 | 0.09, a swap of equivalent atoms 2 |
| 1196.6 | 1210.8 | -14.2 ± 3.37 | 0.0 | 1210.5–1211.5 | 1207.9 | 1170.4 | ring-ip | yes | 0.76 / 0.91 | 0.09, a swap of equivalent atoms 3 |
| 1300.5 | 1326.0 | -25.5 ± 3.37 | 0.0 | 1325.3–1326.4 | 1356.7 | 1314.6 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 3 |
| 1364.8 | 1389.4 | -24.6 ± 3.37 | 0.0 | 1388.9–1390.1 | 1387.2 | 1344.2 | ring-ip | yes | 0.76 / 0.91 | 0.00, the mirror image, rotated |
| 1511.4 | 1541.1 | -29.7 ± 3.37 | 6.24 | 1541.0–1541.1 | 1531.4 | 1484.0 | ring-ip | yes | 0.76 / 0.91 | 0.36, a swap of equivalent atoms 3 |
| 1511.7 | 1541.4 | -29.7 ± 3.37 | 6.24 | 1541.1–1541.6 | 1531.4 | 1484.0 | ring-ip | yes | 0.76 / 0.91 | 0.36, a swap of equivalent atoms 9 |
| 1651.3 | 1689.9 | -38.6 ± 3.37 | 0.0 | 1689.6–1690.1 | 1656.1 | 1604.7 | ring-ip | yes | 0.76 / 0.91 | 0.04, a swap of equivalent atoms 2 |
| 1651.3 | 1689.9 | -38.6 ± 3.37 | 0.0 | 1689.6–1690.2 | 1656.1 | 1604.7 | ring-ip | yes | 0.76 / 0.91 | 0.04, a swap of equivalent atoms 8 |
| 3071.7 | 3217.6 | -145.9 ± 9.15 | 0.0 | 3217.4–3218.1 | 3174.5 | 3047.5 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 3 |
| 3090.2 | 3227.0 | -136.8 ± 9.15 | 0.0 | 3226.7–3227.5 | 3184.1 | 3056.7 | CH-stretch | yes | 0.85 / 1.66 | 0.01, a swap of equivalent atoms 10 |
| 3090.2 | 3227.0 | -136.8 ± 9.15 | 0.0 | 3226.7–3227.5 | 3184.1 | 3056.7 | CH-stretch | yes | 0.85 / 1.66 | 0.01, a swap of equivalent atoms 4 |
| 3111.4 | 3242.5 | -131.1 ± 9.15 | 52.0 | 3242.3–3242.8 | 3199.9 | 3071.9 | CH-stretch | yes | 0.85 / 1.66 | 0.00, a swap of equivalent atoms 2 |
| 3111.4 | 3242.5 | -131.1 ± 9.15 | 52.0 | 3242.3–3242.8 | 3199.9 | 3071.9 | CH-stretch | yes | 0.85 / 1.66 | 0.00, a swap of equivalent atoms 9 |
| 3116.5 | 3253.3 | -136.8 ± 9.15 | 0.0 | 3252.8–3253.7 | 3210.5 | 3082.1 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 3 |

*Network:* release v1.8, `aromir/releases/v1.8` (inside the package); the seeds' tensor files by SHA-256: seed-0 `f4d52d06452e93990ae4b3ef63e5fc9ce5f9c217465f059bdb4597c0bd7cbf1a`, seed-1 `8f2394a2e9997be28f11af76ffb28091d91ea78ab7289a9cf149e3ce9b98c4b9`, seed-2 `d280ddabd42d65f2a813979a18d554b6941dd6b33c1ed169390979f282d51fd8`.

*Positions:* each band is printed at its best estimate — the anharmonic position ν = ω + Δ_anh for 28 of 30 bands; for 1 of them the step's error is not measured for that kind of mode, and no bar is printed, the harmonic position ω for the other 2, each with its reason; ω stands beside every ν; the bar beside a step is the step's error alone — the rms of Δ_anh against its B3LYP VPT2 label — and not the error of ν: ν carries ω's error too, and neither is an error against experiment; the licence is on the harmonic position ω; it says nothing about the anharmonic position ν, for which no licence is claimed.

## What the measured error does not cover

Each test-set molecule was read in one orientation and one atom order. For this molecule:

- A rigid rotation of the molecule moved a position by up to 0.00 cm⁻¹, the largest seen on 4 molecule(s) without a linear group.
- The molecule's mirror image moved a position by up to 0.00 cm⁻¹, the largest seen on 4 molecule(s) without a linear group.
- Another listing of the same atoms in an xyz file moved a position by up to 0.04 cm⁻¹, the largest seen on 4 molecule(s) without a linear group.
- The spread between arbitrary atom orders (the evaluation's atom-order spread) was not measured for this release; the spread between xyz listings put into aromir's canonical order is the one above.
- The heights are computed on the corrected modes with B3LYP's dipole derivatives, which are not corrected: a height carries no error bar.
- One conformer was computed, the one the optimisation reached from aromir's start geometry; another conformer has another spectrum.

## How well the network is known

The rms error of the corrected band positions of the seeds' mean against ωB97X/6-31G*, in cm⁻¹: the error of the version's measurement networks, the same recipe trained without the test sets, and the error bar of this certificate's positions. In square brackets the 95 % interval when the test set's molecules are resampled. The licence is read on the band error of the measurement networks' seed mean, the error bar of what the release networks deliver, as recorded to two decimals; chosen on 16 November 2026, after it and the first-order error per seed had both been measured on both hold-outs.

| family | test set (a), 8 molecules | test set (b), 40 molecules | within the licence line |
|---|---|---|---|
| ring-ip | 0.76 [0.54–1.00], 199 bands | 0.91 [0.80–1.01], 1194 bands | yes |
| CH-stretch | 0.85 [0.35–1.36], 73 bands | 1.66 [1.37–1.94], 410 bands | yes |
| CH-oop | 1.21 [0.79–1.66], 46 bands | 0.85 [0.70–1.02], 84 bands | yes |
| other | 2.36 [1.21–3.46], 156 bands | 1.85 [1.61–2.09], 1258 bands | yes |

- 'other' is within the licence line on test set (a) at 2.36 cm⁻¹, on 8 molecules: resampling the test set's molecules puts the error between 1.21 and 3.46 cm⁻¹, and 13% of the resamples lie above the line.
- test set (a): unseen molecules — eight of the ten molecules set aside on 19 September 2026, before any network was trained; the licence and the promotion are decided on these eight, the set of 30 October on which every version is clean. For v1.8 the other two, benzonitrile and 2-naphthoic acid, are clean as well: on all ten its measurement networks read ring-ip 0.72 [0.51–0.95], CH-stretch 0.78 [0.32–1.27], CH-oop 1.11 [0.76–1.48], other 2.19 [1.15–3.21] cm⁻¹, which decides nothing
- test set (b): held-out scaffolds — the 40 substituted molecules of two ring scaffolds, fluorene (21) and fluoranthene (19), set aside on 8 October 2026, that have analytic Hessians at both levels and a minimum at the low level: of the 41 on that list, 9-nitrofluorene has an imaginary low-level mode, and 30 more fluoranthene children (set b+) have semi-numerical Hessians only and are not read here. No measurement network trained on a molecule containing fluorene's ring system; five that contain fluoranthene's, benzo[k]fluoranthene and four of its derivatives, were trained on
- sources: every error in this record: `aromir evaluate` with the measurement networks (E7_rungC_v18_c07_model_n1196_seed0.pt, E7_rungC_v18_c07_model_n1196_seed1.pt, E7_rungC_v18_c07_model_n1196_seed2.pt) on the two hold-outs as probes/results_m1/aromir_audit_fixes_2026-11-16/holdouts_for_aromir.py of thebreadishard/udacity-capstone-plan (plan 05) writes them; counterpart, within 0.01 cm⁻¹ in every cell: probes/results_m1/aromir_v18_release_2026-12-17/product_error.json (aromir's code on the stored Hessians, in aromir's atom order); the capstone's read in the corpus's atom order is modules/05_support_predictor/out/v18/E7_rungC_v18_c07_product_error.json; the molecules with a band of each family: the same `aromir evaluate` (format 3); the hold-outs are v1.4's, and every count equals v1.4's record, whose counterpart is probes/results_m1/aromir_266_counts_2026-11-18/count_bands.py of thebreadishard/udacity-capstone-plan (plan 05) (the molecules with a low-level mode of the family, which no network changes); hold-out (b)'s description: modules/05_support_predictor/corpus/holdout_b_frozen_2026-10-08.txt (41 molecules) and probes/results_m1/aromir_audit_answers_2026-11-18/scaffolds.log of thebreadishard/udacity-capstone-plan (plan 05); for v1.8's measurement networks probes/results_m1/aromir_v18_release_2026-12-17/holdout_facts.log; 9-nitrofluorene's imaginary mode and set b+: probes/results_m1/aromir_audit_v14_2026-11-18/AUDIT.md, K2; hold-out (a) on ten, which decides nothing: probes/results_m1/aromir_v18_release_2026-12-17/a10_measured.json (`aromir evaluate` with the measurement networks on set 'a' of modules/05_support_predictor/out/v18/E7_rungC_v18_c07_a8read_seed0.json) of thebreadishard/udacity-capstone-plan (plan 05); that none of the ten was trained on: holdout_facts.log beside it

For comparison, the first-order error of each seed alone, the number a training run reports: its mean over the seeds, each seed's value in brackets. It is not the error of what is printed above.

| family | test set (a), 8 molecules | test set (b), 40 molecules |
|---|---|---|
| ring-ip | 1.08 (0.89, 1.17, 1.17) | 1.30 (1.11, 1.36, 1.42) |
| CH-stretch | 0.99 (1.43, 1.00, 0.54) | 2.01 (2.52, 1.94, 1.55) |
| CH-oop | 1.48 (1.21, 1.71, 1.53) | 1.06 (1.11, 1.07, 1.01) |
| other | 3.71 (4.07, 2.45, 4.61) | 2.86 (2.80, 2.51, 3.27) |

A family is a rule, and its name is the evaluation's:

- ring-ip: between 950 and 1750 cm⁻¹ and in the molecular plane: ring stretches and in-plane bends, and with them every other mode there, such as a C=O stretch or a CH₃ deformation; in a non-planar molecule every mode in that window.
- CH-stretch: above 2800 cm⁻¹ with most of its motion on hydrogens: the C–H stretches, and by the same rule an O–H or N–H stretch.
- CH-oop: between 600 and 1050 cm⁻¹, out of the molecular plane and on hydrogens; a non-planar molecule has none, and its C–H wags fall under other or ring-ip.
- other: every mode the three rules above do not take.
