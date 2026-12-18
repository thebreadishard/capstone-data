# Certificate: N#Cc1ccccc1

N#Cc1ccccc1: the infrared spectrum of ΔH network v1.8 (3 seeds), B3LYP/6-31G* corrected towards ωB97X/6-31G* (the DFT proxy: the network's ΔH is trained on ωB97X − B3LYP Hessians). The spectrum is made by the release networks of version 1.8, trained on the 1253 labelled entries of their training pool, the test sets' molecules included (1199 distinct neutral molecules by SMILES and the radical cations of 50 molecules): each of the 3 networks is fitted on a random 85 % of the entries and stopped on the other 15 %, a different 15 % per seed, so not every entry is fitted by every network (with 3 networks about 0.15³ ≈ 0.3 % by none). Its error bars were measured on the measurement networks of the same version — the same recipe trained without the test sets' molecules — on molecules those networks never saw; the release networks themselves have seen the test sets' molecules, so they have no out-of-sample error of their own. Those molecules are test set (a): unseen molecules and test set (b): held-out scaffolds. Its positions are anharmonic where the anharmonic step applies — ν = ω + Δ_anh for 27 of 33 bands, Δ_anh from the model x2* on the molecule's GFN2-xTB force field — and that step is carried without a licence: no family's step reaches the licence line, so it is printed as the best estimate with its error bar as measured against its VPT2 label, CH-oop 8.38 cm⁻¹ (on 2 target molecules); other 3.84 cm⁻¹ (on 2 target molecules); ring-ip 3.37 cm⁻¹ (on 2 target molecules); CH-stretch 9.15 cm⁻¹ (pooled over 39 molecules and 304 modes by an amendment of the registration; the targets' bar was 6.21, and on benzonitrile the step's error was 17.76); the licence that follows is on the harmonic positions ω. 33 of 33 bands are licensed: a band is licensed when its family's error is within 3 cm⁻¹ on every test set (ring-ip, CH-stretch, CH-oop, other), the molecule lies inside the training sizes and holds no charge separation or aromatic ring size the training molecules lack, its low-level mode is real, the band is real for the seeds' mean and for every seed, its own position moved by no more than the licence line in the 11 presentations tried (this molecule turned, mirrored or listed in another atom order), and a band of a C–H family moves carbon-bound hydrogens. Each band's own spread was measured for this molecule: the networks corrected it again in 11 other presentations (8 rotations, 2 mirror images, 1 swap of equivalent atoms), and a band's spread is the furthest its position lay from the printed one in any of them: its distance from the printed presentation, not the range between presentations. The largest is 0.00 cm⁻¹, under rotation 4, and no band moved by more than the licence line. 'other' is within the licence line on test set (a) at 2.36 cm⁻¹, on 8 molecules: resampling the test set's molecules puts the error between 1.21 and 3.46 cm⁻¹, and 13% of the resamples lie above the line. Coupled cluster: not measured for this network version. The errors are against ωB97X/6-31G*, not against experiment: a corrected position estimates that level's harmonic position, which for nearly all modes lies above the measured band, so compare a measured spectrum with the scaled B3LYP positions, printed beside each band as the baseline.

## Molecule

- C7H5N, 13 atoms; the training set spans 8–40 atoms: inside
- in the release networks' training data: the error bars are not an out-of-sample error for this molecule; expect it to be smaller

## Spectrum, band by band (network v1.8, seeds 0, 1, 2)

| position (cm⁻¹) | harmonic ω | anharmonic step Δ_anh ± its bar | height (km/mol) | ω's range over seeds and mean | B3LYP | scaled B3LYP | family | ω licensed | family's measured error of ω on test set (a) / (b), cm⁻¹ | own spread of ω (cm⁻¹), under |
|---|---|---|---|---|---|---|---|---|---|---|
| 167.6 | 167.6 | harmonic: no model was measured for this family in this range | 1.84 | 167.5–167.6 | 147.1 | 144.0 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 6 |
| 190.1 | 190.1 | harmonic: no model was measured for this family in this range | 4.42 | 189.7–190.6 | 164.6 | 161.2 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, the mirror image, rotated |
| 410.7 | 410.7 | harmonic: no model was measured for this family in this range | 1.02 | 409.8–411.5 | 392.0 | 383.8 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, the mirror image, rotated |
| 421.0 | 421.0 | harmonic: no model was measured for this family in this range | 0.0 | 420.5–421.7 | 410.9 | 402.3 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 2 |
| 467.7 | 467.7 | harmonic: no model was measured for this family in this range | 0.0 | 467.5–467.8 | 465.5 | 455.7 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, a swap of equivalent atoms 1 |
| 570.1 | 575.1 | -5.0 ± 3.84 | 0.2 | 573.9–576.2 | 558.9 | 547.1 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 4 |
| 574.6 | 582.9 | -8.3 (its error not measured) | 16.13 | 581.3–585.1 | 569.9 | 557.9 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 5 |
| 637.1 | 643.5 | -6.4 ± 3.84 | 0.14 | 643.1–644.1 | 638.3 | 624.9 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, the mirror image, rotated |
| 703.6 | 714.3 | -10.7 ± 8.38 | 25.47 | 714.0–714.5 | 703.9 | 689.1 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 1 |
| 773.3 | 781.9 | -8.6 ± 3.84 | 2.19 | 781.8–782.1 | 774.6 | 758.4 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 8 |
| 779.4 | 791.9 | -12.5 ± 8.38 | 30.31 | 791.7–792.2 | 777.3 | 761.0 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 8 |
| 868.9 | 877.7 | -8.8 ± 8.38 | 0.0 | 876.6–878.9 | 861.2 | 843.1 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 2 |
| 953.5 | 963.8 | -10.3 ± 8.38 | 2.39 | 962.8–964.3 | 941.2 | 921.4 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 7 |
| 994.2 | 1006.1 | -11.9 ± 8.38 | 0.0 | 1005.5–1006.8 | 976.1 | 955.6 | CH-oop | yes | 1.21 / 0.85 | 0.00, the mirror image, rotated |
| 1011.2 | 1026.1 | -14.9 ± 3.37 | 0.52 | 1025.9–1026.5 | 1018.0 | 996.6 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 5 |
| 1021.7 | 1035.4 | -13.7 ± 8.38 | 0.02 | 1035.0–1035.8 | 1007.6 | 986.4 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 1 |
| 1048.3 | 1065.4 | -17.1 ± 3.37 | 2.54 | 1065.2–1065.5 | 1055.9 | 1033.8 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 6 |
| 1104.2 | 1120.2 | -16.0 ± 3.37 | 2.92 | 1120.1–1120.4 | 1112.9 | 1078.4 | ring-ip | yes | 0.76 / 0.91 | 0.00, the mirror image, rotated |
| 1177.9 | 1190.6 | -12.7 ± 3.37 | 0.35 | 1190.1–1191.2 | 1197.3 | 1160.2 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 5 |
| 1198.6 | 1214.7 | -16.1 ± 3.37 | 0.91 | 1214.3–1215.2 | 1211.4 | 1173.9 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 5 |
| 1226.5 | 1246.8 | -20.3 ± 3.37 | 0.53 | 1246.6–1246.9 | 1227.0 | 1189.0 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 1 |
| 1282.6 | 1308.2 | -25.6 ± 3.37 | 1.7 | 1307.7–1308.5 | 1339.0 | 1297.5 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 7 |
| 1339.3 | 1364.4 | -25.1 ± 3.37 | 0.46 | 1364.1–1364.9 | 1367.7 | 1325.3 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 1 |
| 1475.5 | 1504.2 | -28.7 ± 3.37 | 6.39 | 1504.0–1504.6 | 1491.9 | 1445.7 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 6 |
| 1523.7 | 1554.7 | -31.0 ± 3.37 | 8.19 | 1554.4–1554.9 | 1540.7 | 1492.9 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 7 |
| 1627.6 | 1665.9 | -38.3 ± 3.37 | 0.79 | 1665.5–1666.2 | 1633.6 | 1583.0 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 5 |
| 1660.0 | 1698.4 | -38.4 ± 3.37 | 0.87 | 1698.1–1698.6 | 1660.2 | 1608.7 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 3 |
| 2386.7 | 2386.7 | harmonic: no model was measured for this family in this range | 26.75 | 2386.3–2387.1 | 2349.0 | 2276.2 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 7 |
| 3088.7 | 3235.3 | -146.6 ± 9.15 | 0.04 | 3234.8–3236.0 | 3192.6 | 3064.8 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 7 |
| 3110.7 | 3245.2 | -134.5 ± 9.15 | 5.6 | 3244.6–3245.6 | 3202.9 | 3074.7 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 5 |
| 3118.5 | 3253.6 | -135.1 ± 9.15 | 15.29 | 3253.1–3254.3 | 3211.3 | 3082.9 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 5 |
| 3141.1 | 3262.7 | -121.6 ± 9.15 | 12.95 | 3262.6–3262.9 | 3220.9 | 3092.1 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 1 |
| 3127.3 | 3265.9 | -138.6 ± 9.15 | 3.21 | 3265.5–3266.2 | 3223.7 | 3094.7 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 5 |

*Network:* release v1.8, `aromir/releases/v1.8` (inside the package); the seeds' tensor files by SHA-256: seed-0 `f4d52d06452e93990ae4b3ef63e5fc9ce5f9c217465f059bdb4597c0bd7cbf1a`, seed-1 `8f2394a2e9997be28f11af76ffb28091d91ea78ab7289a9cf149e3ce9b98c4b9`, seed-2 `d280ddabd42d65f2a813979a18d554b6941dd6b33c1ed169390979f282d51fd8`.

*Positions:* each band is printed at its best estimate — the anharmonic position ν = ω + Δ_anh for 27 of 33 bands; for 1 of them the step's error is not measured for that kind of mode, and no bar is printed, the harmonic position ω for the other 6, each with its reason; ω stands beside every ν; the bar beside a step is the step's error alone — the rms of Δ_anh against its B3LYP VPT2 label — and not the error of ν: ν carries ω's error too, and neither is an error against experiment; the licence is on the harmonic position ω; it says nothing about the anharmonic position ν, for which no licence is claimed.

## What the measured error does not cover

Each test-set molecule was read in one orientation and one atom order. For this molecule:

- A rigid rotation of the molecule moved a position by up to 0.00 cm⁻¹, the largest seen on 3 molecule(s) with a linear group.
- The molecule's mirror image moved a position by up to 0.00 cm⁻¹, the largest seen on 3 molecule(s) with a linear group.
- Another listing of the same atoms in an xyz file moved a position by up to 0.07 cm⁻¹, the largest seen on 3 molecule(s) with a linear group.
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
