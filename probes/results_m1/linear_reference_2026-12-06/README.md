# The linear bend's reference from the molecule (TASKS 349, 06 Dec 2026)

geomeTRIC builds a linear centre's two `LinearAngle` bends on a reference vector `e0`, the lab axis least parallel to a–c, so their
B rows turn with the molecule (TASKS 287, `../linear_angle_rotation_2026-11-19/`). The repair is one rule, in module 05
(`m05/internal_coords.py: linear_reference, set_linear_references`) and in aromir (`aromir.network.primitives`), behind the setting
`linear_reference` (`lab` = the carried recipe and every bundled release; `molecule` = the repair): the principal axis of the other
atoms' second moment perpendicular to a–c about b (weights 1/r²), its sign by the weighted third moment, at a symmetry by the first
listed off-axis atom; refused where the two perpendicular moments are within 1e-6 of each other.

**Scan** (`scan_reference.py`, run spec `linear_reference_scan`, 5 s, 94 MB): 217 molecules of the 19 Nov count, 315 centres. The
smallest relative gap between the two perpendicular moments is 0.43 (none below 1e-3), so the axis is everywhere well defined; the
relative third moment falls to 9e-7 only for near-symmetric molecules (phenylacetylene and its kin), far above rotation rounding
(1e-15). A first rule tried for the sign (the first atom past 10 % of the largest projection) had atoms within 1e-4 of its cut; the
third moment replaced it. `reference_scan.tsv`.

**Regression pin** (`pin_inputs.py`, `compare_pins.py`; run specs `linear_reference_pin_trunk`, `linear_reference_pin_branch`): hashes
of Wilson B from both of module 05's builders, the pattern's pairs/features/classes and the parities, for all 1,362 corpus molecules,
carried and canonical (cos) settings. Trunk (master ad3afc54) against the branch: under `lab` 0 differences over 2,724
(molecule, setting); under `molecule` 0 differences on the 1,136 molecules without a linear centre; on the 226 with one every input
changes (452 of 452), no builder error. `pin_trunk.json`, `pin_branch_lab.json`, `pin_branch_molecule.json`.

**Cross-check** (`cross_check.py`, run spec `linear_reference_cross_check`, 14 s, 315 MB): module 05's and aromir's rule on the 226
molecules, 648 linear bends — largest e0 difference 0.0, largest Wilson B difference 0.0 (carried and canonical, `molecule`).

**Tests:** module 05 `tests/test_linear_reference.py` (rotation covariance of B and the pair features on ethynylpyridine B_17f1611949
and phenylacetylene A_a848c04a21, the lab defect, only the linear rows change, phenanthrene unchanged, parities, the sign rules, the
refusals) and the settings through config, record and target cache in `tests/test_rungC_primitive_settings.py`; aromir
`tests/test_network_linear_reference.py` (17 tests, the same on stored benzonitrile and biphenyl, checkpoint conversion, the bundled
release stays `lab`).

**Review and landing (06 Dec, 22:16).** aromir (4 findings): the card now names the setting; a parity test asserts one odd and one even bend; the refusal gap went from 1e-6 to 1e-2 (an allene-like centre's axis would follow geometry noise), and the sign's dependence on optimiser noise near a symmetry is named as a gauge for step 2 — both the user's choice. m05 (5 findings, no production bug): tests for the bends' sines, the parities under rotation and phenanthrene's sines. Landed: capstone master 906bf20a (review record), aromir main 62b8883; its CI failed on the card (the shipped v1.x cards' wording had changed, two suites I had not re-run), fixed in 79de1a0 — the lab reference adds no words.
