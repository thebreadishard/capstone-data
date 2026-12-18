# aromir's anharmonic step against module 08 (TASKS 429, 17 Dec 2026)

aromir branch `anharmonic-step` (PR thebreadishard/aromir#10). Module 08's step 6
(`modules/08_industry_synthesis/m08/anharmonic.py`), ported; module 08 unchanged.

## Same Hessians, same answer

`compare_stored_field.py` runs aromir's step on module 08's stored dxtb Hessians, matched by
geometry (worst gap 1.6e-10 bohr benzene, 2e-15 benzonitrile): every mode's and band's step
and every printed ν agree to 1e-6 cm⁻¹ (`stored_field_benzene.log`,
`stored_field_benzonitrile.log`). Benzene is served 13 modes with the other sign (aromir fixes
a mode's sign; VPT2 does not see it). The only change is the CH-stretch bar, 6.21 → 9.15
(amendment 2). `make_benzene_fixture.py` wrote aromir's test fixture from the benzene run.

## Fresh runs

`real_runs.sh` under `probes/runspecs/aromir_anharmonic_real.json` (launched 11:52, ended 12:52,
exit 0): `aromir spectrum` with xtb 6.7.1 and dxtb 0.4.0, 2 processes × 4 threads, networks
v1.8 (module 08 ran v1.4, so `first_run_checks.py` compares per B3LYP mode).
Log: `first_run_checks.log`.

| | benzene | benzonitrile |
|---|---|---|
| bands at anharmonic positions (module 08 the same) | 28 of 30 | 27 of 33 |
| check 1: Δ within min(0.3 × bar, 2.0) + 0.1 | 29 of 30; mode 19 off by 1.95 (bound 1.11) | all; largest gap 0.30 |
| check 2: no mode lost | holds | holds |
| check 3: point-group pairs carry one step | 10 pairs, none split | no pairs |
| field time; a program's peak memory | 583 s; 1863 MB | 1042 s; 2390 MB |

Module 08's own two benzonitrile runs differ by at most 0.05 cm⁻¹ (the floor).

**Benzene mode 19** (ring in-plane, ω 1387): `diagnose_mode_shift.py`. The two xtb minima agree to
2.8e-6 bohr in every pair distance and the partner's ω to 0.01 cm⁻¹ (1304.50), yet its ν_DVPT2
is 1281.98 here and 1284.40 in module 08. The basis inside a degenerate xtb pair is whatever
the eigensolver returns, and the resonance test and the deperturbation depend on it: resonance
(18, (1, 9)) here against (18, (1, 8)) there; 8 resonances against 10. Module 08's method has
the same dependence; benzonitrile, without pairs, does not show it. The port keeps the method
as carried; the fix is a recipe change (TASKS 434).

## Check 3

Module 08's first-run check 3 calls two modes a pair within 0.05 cm⁻¹. v1.8's partners lie up to
0.36 apart (TASKS 427), so that check would test nothing; `first_run_checks.py` takes the pairs
from the point group of the corrected B3LYP modes.
