# Certificate: c1cc2ccc3cccc4ccc(c1)c2c34

c1cc2ccc3cccc4ccc(c1)c2c34: the infrared spectrum of ΔH network v1.8 (3 seeds), B3LYP/6-31G* corrected towards ωB97X/6-31G* (the DFT proxy: the network's ΔH is trained on ωB97X − B3LYP Hessians). The spectrum is made by the release networks of version 1.8, trained on the 1253 labelled entries of their training pool, the test sets' molecules included (1199 distinct neutral molecules by SMILES and the radical cations of 50 molecules): each of the 3 networks is fitted on a random 85 % of the entries and stopped on the other 15 %, a different 15 % per seed, so not every entry is fitted by every network (with 3 networks about 0.15³ ≈ 0.3 % by none). Its error bars were measured on the measurement networks of the same version — the same recipe trained without the test sets' molecules — on molecules those networks never saw; the release networks themselves have seen the test sets' molecules, so they have no out-of-sample error of their own. Those molecules are test set (a): unseen molecules and test set (b): held-out scaffolds. Its positions are harmonic: the anharmonic step was switched off — the run was asked for harmonic positions (--no-anharmonic). 72 of 72 bands are licensed: a band is licensed when its family's error is within 3 cm⁻¹ on every test set (ring-ip, CH-stretch, CH-oop, other), the molecule lies inside the training sizes and holds no charge separation or aromatic ring size the training molecules lack, its low-level mode is real, the band is real for the seeds' mean and for every seed, its own position moved by no more than the licence line in the 13 presentations tried (this molecule turned, mirrored or listed in another atom order), and a band of a C–H family moves carbon-bound hydrogens. Each band's own spread was measured for this molecule: the networks corrected it again in 13 other presentations (8 rotations, 2 mirror images, 3 swaps of equivalent atoms), and a band's spread is the furthest its position lay from the printed one in any of them: its distance from the printed presentation, not the range between presentations. The largest is 0.00 cm⁻¹, under rotation 7, and no band moved by more than the licence line. 'other' is within the licence line on test set (a) at 2.36 cm⁻¹, on 8 molecules: resampling the test set's molecules puts the error between 1.21 and 3.46 cm⁻¹, and 13% of the resamples lie above the line. Coupled cluster: not measured for this network version. The errors are against ωB97X/6-31G*, not against experiment: a corrected harmonic position ω estimates that level's harmonic position, which for nearly all modes lies above the measured band, so compare a measured spectrum with the scaled B3LYP positions, printed beside each band as the baseline.

## Molecule

- C16H10, 26 atoms; the training set spans 8–40 atoms: inside
- in the release networks' training data: the error bars are not an out-of-sample error for this molecule; expect it to be smaller

## Spectrum, band by band (network v1.8, seeds 0, 1, 2)

| position (cm⁻¹) | harmonic ω | anharmonic step Δ_anh ± its bar | height (km/mol) | ω's range over seeds and mean | B3LYP | scaled B3LYP | family | ω licensed | family's measured error of ω on test set (a) / (b), cm⁻¹ | own spread of ω (cm⁻¹), under |
|---|---|---|---|---|---|---|---|---|---|---|
| 110.8 | 110.8 | — | 0.24 | 110.2–111.3 | 101.2 | 99.0 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 2 |
| 170.4 | 170.4 | — | 0.0 | 169.7–170.8 | 154.5 | 151.2 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 8 |
| 219.1 | 219.1 | — | 6.27 | 219.1–219.2 | 218.6 | 214.0 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 7 |
| 258.6 | 258.6 | — | 0.0 | 258.2–259.3 | 252.3 | 247.0 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 2 |
| 278.2 | 278.2 | — | 0.0 | 277.4–279.0 | 266.8 | 261.2 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, the mirror image, rotated |
| 364.0 | 364.0 | — | 1.3 | 363.7–364.1 | 358.4 | 350.8 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 3 |
| 414.5 | 414.5 | — | 0.0 | 414.3–414.7 | 412.3 | 403.7 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 3 |
| 419.4 | 419.4 | — | 0.0 | 418.1–420.3 | 404.4 | 395.9 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 8 |
| 466.3 | 466.3 | — | 0.0 | 466.2–466.4 | 462.3 | 452.6 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 1 |
| 511.5 | 511.5 | — | 2.39 | 511.2–511.9 | 506.9 | 496.3 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 5 |
| 513.8 | 513.8 | — | 0.0 | 513.1–513.8 | 507.4 | 496.8 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 4 |
| 513.8 | 513.8 | — | 1.14 | 513.7–514.6 | 501.7 | 491.2 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 1 |
| 528.9 | 528.9 | — | 0.0 | 527.0–530.3 | 517.5 | 506.6 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 4 |
| 548.5 | 548.5 | — | 0.0 | 546.9–549.5 | 545.1 | 533.7 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 8 |
| 555.9 | 555.9 | — | 2.61 | 555.8–555.9 | 554.1 | 542.5 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 4 |
| 601.1 | 601.1 | — | 0.0 | 600.2–602.8 | 586.7 | 574.3 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, the mirror image, rotated |
| 604.7 | 604.7 | — | 0.0 | 604.4–604.8 | 598.0 | 585.4 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, the mirror image, rotated |
| 704.6 | 704.6 | — | 0.0 | 703.4–705.8 | 691.9 | 677.4 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 4 |
| 708.7 | 708.7 | — | 0.17 | 708.5–708.9 | 704.7 | 689.9 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, the mirror image, rotated |
| 741.3 | 741.3 | — | 26.34 | 740.1–742.5 | 729.3 | 713.9 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 7 |
| 755.0 | 755.0 | — | 0.0 | 754.5–755.5 | 749.7 | 733.9 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 8 |
| 772.7 | 772.7 | — | 9.83 | 772.6–772.7 | 763.7 | 747.7 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 7 |
| 801.7 | 801.7 | — | 0.0 | 801.0–802.3 | 788.8 | 772.2 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 3 |
| 820.6 | 820.6 | — | 0.0 | 820.5–820.8 | 815.0 | 797.9 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 7 |
| 831.4 | 831.4 | — | 0.0 | 830.7–832.6 | 821.3 | 804.0 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 7 |
| 845.2 | 845.2 | — | 3.37 | 844.9–845.5 | 835.7 | 818.1 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 1 |
| 863.3 | 863.3 | — | 0.0 | 861.0–864.8 | 849.2 | 831.4 | other | yes, on thin ground (see above) | 2.36 / 1.85 | 0.00, rotation 6 |
| 880.7 | 880.7 | — | 95.31 | 879.8–881.4 | 866.3 | 848.1 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 7 |
| 927.8 | 927.8 | — | 0.0 | 926.7–928.7 | 900.1 | 881.2 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 8 |
| 943.2 | 943.2 | — | 0.0 | 942.2–944.1 | 916.5 | 897.3 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 8 |
| 992.2 | 992.2 | — | 0.08 | 992.1–992.3 | 985.4 | 964.7 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 7 |
| 997.2 | 997.2 | — | 0.0 | 996.9–997.8 | 964.6 | 944.3 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 1 |
| 1004.7 | 1004.7 | — | 1.89 | 1004.6–1004.8 | 972.3 | 951.9 | CH-oop | yes | 1.21 / 0.85 | 0.00, the mirror image, rotated |
| 1005.9 | 1005.9 | — | 0.0 | 1004.9–1007.4 | 973.3 | 952.8 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 7 |
| 1016.7 | 1016.7 | — | 0.0 | 1016.1–1017.8 | 984.9 | 964.2 | CH-oop | yes | 1.21 / 0.85 | 0.00, rotation 7 |
| 1023.5 | 1023.5 | — | 0.77 | 1023.1–1024.1 | 1014.5 | 993.2 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 3 |
| 1110.2 | 1110.2 | — | 0.0 | 1109.9–1110.5 | 1100.3 | 1077.2 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 3 |
| 1130.9 | 1130.9 | — | 5.99 | 1130.6–1131.1 | 1123.1 | 1088.2 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 4 |
| 1141.4 | 1141.4 | — | 0.0 | 1141.1–1141.7 | 1131.5 | 1096.4 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 6 |
| 1147.5 | 1147.5 | — | 0.16 | 1147.2–1148.1 | 1179.3 | 1142.7 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 1 |
| 1180.5 | 1180.5 | — | 0.0 | 1180.3–1180.7 | 1177.6 | 1141.1 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 3 |
| 1211.5 | 1211.5 | — | 0.0 | 1211.3–1211.7 | 1207.2 | 1169.7 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 4 |
| 1217.2 | 1217.2 | — | 10.68 | 1217.0–1217.7 | 1215.0 | 1177.3 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 1 |
| 1242.4 | 1242.4 | — | 2.02 | 1242.3–1242.6 | 1242.1 | 1203.6 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 6 |
| 1274.2 | 1274.2 | — | 0.0 | 1273.8–1274.9 | 1271.2 | 1231.8 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 5 |
| 1285.3 | 1285.3 | — | 2.76 | 1285.0–1285.7 | 1277.5 | 1237.9 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 6 |
| 1289.4 | 1289.4 | — | 0.0 | 1289.0–1289.7 | 1276.0 | 1236.4 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 1 |
| 1326.2 | 1326.2 | — | 6.61 | 1325.8–1326.8 | 1360.7 | 1318.5 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 2 |
| 1377.2 | 1377.2 | — | 0.0 | 1376.8–1377.8 | 1362.4 | 1320.2 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 7 |
| 1392.1 | 1392.1 | — | 0.0 | 1391.1–1392.8 | 1416.9 | 1373.0 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 7 |
| 1453.8 | 1453.8 | — | 0.0 | 1453.6–1454.0 | 1450.2 | 1405.3 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 1 |
| 1466.2 | 1466.2 | — | 0.0 | 1465.7–1467.1 | 1441.2 | 1396.5 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 7 |
| 1484.1 | 1484.1 | — | 9.98 | 1483.7–1484.3 | 1473.3 | 1427.7 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 2 |
| 1490.2 | 1490.2 | — | 2.36 | 1489.5–1491.1 | 1472.8 | 1427.1 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 5 |
| 1524.0 | 1524.0 | — | 1.14 | 1523.7–1524.2 | 1497.7 | 1451.2 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 7 |
| 1566.0 | 1566.0 | — | 1.94 | 1565.7–1566.5 | 1531.9 | 1484.4 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 5 |
| 1576.5 | 1576.5 | — | 0.0 | 1575.7–1577.1 | 1551.6 | 1503.5 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 7 |
| 1637.1 | 1637.1 | — | 0.0 | 1636.5–1637.5 | 1613.4 | 1563.4 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 4 |
| 1679.3 | 1679.3 | — | 0.0 | 1679.0–1679.5 | 1639.9 | 1589.0 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 1 |
| 1687.2 | 1687.2 | — | 11.36 | 1686.2–1688.2 | 1651.4 | 1600.2 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 5 |
| 1691.8 | 1691.8 | — | 3.87 | 1691.3–1692.5 | 1662.6 | 1611.0 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 4 |
| 1734.5 | 1734.5 | — | 0.0 | 1734.0–1735.1 | 1686.3 | 1634.0 | ring-ip | yes | 0.76 / 0.91 | 0.00, rotation 1 |
| 3220.0 | 3220.0 | — | 4.12 | 3219.7–3220.3 | 3175.5 | 3048.5 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 1 |
| 3220.1 | 3220.1 | — | 0.0 | 3219.8–3220.5 | 3175.8 | 3048.8 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 1 |
| 3221.7 | 3221.7 | — | 0.0 | 3221.6–3221.7 | 3178.4 | 3051.3 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 4 |
| 3221.7 | 3221.7 | — | 0.25 | 3221.7–3221.8 | 3179.0 | 3051.9 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 4 |
| 3229.7 | 3229.7 | — | 32.4 | 3229.4–3230.0 | 3185.6 | 3058.2 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 4 |
| 3229.9 | 3229.9 | — | 0.0 | 3229.6–3230.2 | 3186.4 | 3058.9 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 4 |
| 3238.6 | 3238.6 | — | 70.69 | 3238.3–3238.9 | 3194.9 | 3067.1 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 1 |
| 3239.0 | 3239.0 | — | 0.0 | 3238.7–3239.4 | 3195.0 | 3067.2 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 1 |
| 3246.5 | 3246.5 | — | 80.09 | 3246.3–3246.8 | 3203.9 | 3075.7 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 2 |
| 3246.9 | 3246.9 | — | 0.0 | 3246.8–3247.2 | 3204.4 | 3076.2 | CH-stretch | yes | 0.85 / 1.66 | 0.00, rotation 2 |

*Network:* release v1.8, `aromir/releases/v1.8` (inside the package); the seeds' tensor files by SHA-256: seed-0 `f4d52d06452e93990ae4b3ef63e5fc9ce5f9c217465f059bdb4597c0bd7cbf1a`, seed-1 `8f2394a2e9997be28f11af76ffb28091d91ea78ab7289a9cf149e3ce9b98c4b9`, seed-2 `d280ddabd42d65f2a813979a18d554b6941dd6b33c1ed169390979f282d51fd8`.

*Positions:* positions are harmonic (ω): the anharmonic step was switched off — the run was asked for harmonic positions (--no-anharmonic).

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
