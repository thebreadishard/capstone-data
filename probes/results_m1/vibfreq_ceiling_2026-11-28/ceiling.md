# An upper bound on what a per-kind correction achieves, on VIBFREQ1295

`probes/vibfreq_ceiling.py` on `VIBFREQ1295_Data.tab` (sha256 28334e40215e5540…): the dataset's 132 experimental fundamentals of 6 rings (pyridine, pyrrole, pyrazine, furan, 1,3-oxazole, 1,2-oxazole) against its CCSD(T)-F12c harmonic value per mode, each correction fitted leaving one molecule out. Errors are predicted minus experimental, in cm⁻¹. 46 of the experimental values are whole numbers. The residual mixes mode-specific anharmonicity, the harmonic values' own error and the dataset's pairing and labels; a defensible reassignment of the furan and pyrrole labels moved the mean absolute errors by at most 0.4 cm⁻¹ (the review of the script).

## All six rings

| kind | modes | model | MAE | median | MAE without the worst 5 % | MAE fitted on all | bias | 95th pct | within 2 cm⁻¹ | sd of the molecules' bias |
|---|---|---|---|---|---|---|---|---|---|---|
| out of plane | 38 | none | 9.2 | 9.2 | 8.5 | 9.2 | +8.0 | 15.6 | 2 of 38 | 4.3 |
| out of plane | 38 | offset | 5.1 | 3.6 | 4.1 | 4.8 | -0.1 | 14.7 | 11 of 38 | 5.1 |
| out of plane | 38 | scale | 4.6 | 2.8 | 3.8 | 4.4 | -0.2 | 15.1 | 16 of 38 | 4.9 |
| out of plane | 38 | affine | 4.9 | 3.5 | 4.0 | 4.4 | -0.1 | 15.1 | 15 of 38 | 5.0 |
| other in plane | 70 | none | 26.3 | 25.3 | 24.7 | 26.3 | +26.3 | 47.2 | 2 of 70 | 2.4 |
| other in plane | 70 | offset | 10.6 | 9.8 | 9.5 | 10.5 | -0.0 | 24.3 | 8 of 70 | 3.0 |
| other in plane | 70 | scale | 6.7 | 5.6 | 5.8 | 6.6 | -1.1 | 15.9 | 12 of 70 | 2.9 |
| other in plane | 70 | affine | 5.2 | 3.6 | 4.5 | 5.1 | -0.0 | 12.4 | 19 of 70 | 2.9 |
| X-H stretch | 24 | none | 137.3 | 131.7 | 134.5 | 137.3 | +137.3 | 165.2 | 0 of 24 | 9.2 |
| X-H stretch | 24 | offset | 11.7 | 8.6 | 9.9 | 10.7 | -0.3 | 29.2 | 2 of 24 | 11.1 |
| X-H stretch | 24 | scale | 10.9 | 8.4 | 9.1 | 9.9 | -0.3 | 27.7 | 1 of 24 | 10.5 |
| X-H stretch | 24 | affine | 11.3 | 9.5 | 9.3 | 9.5 | +0.7 | 28.2 | 3 of 24 | 10.9 |

## Without furan (one label used for both kinds; pyrrole's suspected exchange of two labels remains)

| kind | modes | model | MAE | median | MAE without the worst 5 % | MAE fitted on all | bias | 95th pct | within 2 cm⁻¹ | sd of the molecules' bias |
|---|---|---|---|---|---|---|---|---|---|---|
| out of plane | 32 | none | 9.4 | 9.3 | 8.5 | 9.4 | +8.2 | 15.7 | 2 of 32 | 4.7 |
| out of plane | 32 | offset | 5.4 | 3.9 | 4.2 | 4.9 | -0.1 | 17.8 | 9 of 32 | 5.9 |
| out of plane | 32 | scale | 4.8 | 3.2 | 3.8 | 4.4 | -0.3 | 17.1 | 12 of 32 | 5.6 |
| out of plane | 32 | affine | 5.3 | 3.9 | 4.3 | 4.5 | -0.2 | 17.4 | 10 of 32 | 5.7 |
| other in plane | 59 | none | 26.3 | 25.8 | 24.7 | 26.3 | +26.3 | 48.1 | 2 of 59 | 2.7 |
| other in plane | 59 | offset | 11.1 | 10.2 | 10.1 | 10.9 | -0.1 | 24.9 | 7 of 59 | 3.5 |
| other in plane | 59 | scale | 7.3 | 6.1 | 6.4 | 7.1 | -1.2 | 18.4 | 9 of 59 | 3.3 |
| other in plane | 59 | affine | 5.5 | 3.9 | 4.7 | 5.3 | -0.1 | 13.6 | 17 of 59 | 3.4 |
| X-H stretch | 20 | none | 138.9 | 137.9 | 137.3 | 138.9 | +138.9 | 165.6 | 0 of 20 | 9.0 |
| X-H stretch | 20 | offset | 12.3 | 9.2 | 11.3 | 11.3 | -0.5 | 27.9 | 4 of 20 | 11.4 |
| X-H stretch | 20 | scale | 11.1 | 9.1 | 10.1 | 10.1 | -0.5 | 27.8 | 2 of 20 | 10.4 |
| X-H stretch | 20 | affine | 11.4 | 8.6 | 10.2 | 9.6 | -0.9 | 28.0 | 2 of 20 | 11.6 |
