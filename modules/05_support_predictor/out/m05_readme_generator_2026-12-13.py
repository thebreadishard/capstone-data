"""Writes module 05's README.md with every number read from notebook/results.json and the stored notebook's cell times.

A sentence whose wording depends on a number is guarded: the script stops instead of writing a false sentence."""
import json
import os
import sys
from datetime import datetime
from pathlib import Path

MODULE = Path(sys.argv[1])
R = json.loads((MODULE / "notebook" / "results.json").read_text(encoding="utf-8"))
OLD = json.loads((MODULE / "notebook" / "results_2026-10-08.json").read_text(encoding="utf-8"))
NB = json.loads((MODULE / "notebook" / "deep_learning.ipynb").read_text(encoding="utf-8"))
rms, ap = R["test_rms"], R["pair_ap"]
FAM = {"ring-ip": "ring in-plane", "CH-oop": "C–H out-of-plane", "CH-stretch": "C–H stretch", "other": "other"}
if R["quick"] or R["seeds"] != [0, 1, 2] or R["epochs"] != 30:
    raise SystemExit("results.json is not the full run (30 epochs, seeds 0-2)")


def gap(first: str, second: str, what: str) -> float:
    return max(abs(rms[f][first][what] - rms[f][second][what]) for f in rms)


ring, stretch = rms["ring-ip"], rms["CH-stretch"]
coupling_gap = max(gap("baseline", "zero", "coup"), gap("4 layers", "zero", "coup"))
depth_gap = gap("baseline", "4 layers", "diag")
beats = [f for f in rms if rms[f]["baseline"]["diag"] < min(rms[f]["zero"]["diag"], rms[f]["family-median"]["diag"])]
not_beaten = [f for f in rms if f not in beats]
best = [e for v in R["best_epochs"].values() for e in v]
if coupling_gap > 0.15:
    raise SystemExit(f"couplings differ from the zero rule by {coupling_gap:.2f}: 'not learned' needs rewording")
deeper_better = [f for f in rms if rms[f]["4 layers"]["diag"] < rms[f]["baseline"]["diag"]]
deeper_worse = [f for f in rms if rms[f]["4 layers"]["diag"] > rms[f]["baseline"]["diag"]]
if not (deeper_better and deeper_worse):
    raise SystemExit(f"four layers better in {deeper_better}, worse in {deeper_worse}: 'no consistent gain' needs rewording")
capped = sum(e >= R["epochs"] - 6 for e in best)
if not 0 < capped < len(best):
    raise SystemExit(f"best epochs {best}: the sentence on early stopping and the cap needs rewording")
if not_beaten != ["CH-stretch"]:
    raise SystemExit(f"families where the baseline does not beat both rules: {not_beaten}; the text names the C-H stretch")
if any(e < R["epochs"] - 6 for e in R["best_epochs"]["baseline"]):
    raise SystemExit("early stopping ended a baseline run: the bullet on the training budget needs rewording")
if abs(rms["ring-ip"]["baseline"]["diag"] - OLD["test_rms"]["ring-ip"]["baseline"]["diag"]) > 1.0:
    raise SystemExit("this run and the run of 8 October differ by more than 1 cm-1 on the ring family: look before writing")

repeat_gap = max(abs(rms[f][m][w] - OLD["test_rms"][f][m][w]) for f in rms for m in ("baseline", "4 layers") for w in ("diag", "coup"))
if depth_gap > 2 * repeat_gap:
    raise SystemExit(f"depth gap {depth_gap:.2f} against a repeat gap of {repeat_gap:.2f}: 'of the same size' needs rewording")
stamps = [c["metadata"]["execution"]["iopub.execute_input"][:10] for c in NB["cells"] if c.get("metadata", {}).get("execution")]
if len(set(stamps)) != 1:
    raise SystemExit(f"the stored notebook was executed on more than one date: {sorted(set(stamps))}")
run_date = datetime.fromisoformat(stamps[0]).strftime("%d %B %Y").lstrip("0")
old_ring = OLD["test_rms"]["ring-ip"]["baseline"]["diag"]
median_word = "better than" if stretch["family-median"]["diag"] < stretch["baseline"]["diag"] else "as good as"
beyond_repeat = [FAM[f] for f in rms if abs(rms[f]["4 layers"]["diag"] - rms[f]["baseline"]["diag"]) > repeat_gap]
depth_against_repeat = ("the difference between two and four layers is nowhere larger than that" if not beyond_repeat
                        else "the difference between two and four layers is larger than that in the "
                        + " and ".join(f"'{name}'" if name == "other" else name for name in beyond_repeat)
                        + (" family only" if len(beyond_repeat) == 1 else " families"))
old_epochs = [e + 1 for e in OLD["best_epochs"]["4 layers"]]
new_epochs = [e + 1 for e in R["best_epochs"]["4 layers"]]
if old_epochs == new_epochs:
    raise SystemExit("the four-layer best epochs of the two executions are equal: the sentence on what moved needs rewording")
seconds = 0.0
for cell in NB["cells"]:
    ex = cell.get("metadata", {}).get("execution", {})
    if ex.get("iopub.execute_input") and ex.get("shell.execute_reply"):
        seconds += (datetime.fromisoformat(ex["shell.execute_reply"].replace("Z", "+00:00"))
                    - datetime.fromisoformat(ex["iopub.execute_input"].replace("Z", "+00:00"))).total_seconds()
minutes = round(seconds / 60)
if not 5 <= minutes <= 60:
    raise SystemExit(f"stored run time {minutes} min is outside what the text expects")

rows = "\n".join(
    f"| {FAM[f]} | {rms[f]['zero']['diag']:.2f} | {rms[f]['family-median']['diag']:.2f} | {rms[f]['baseline']['diag']:.2f} | "
    f"{rms[f]['4 layers']['diag']:.2f} | {rms[f]['zero']['coup']:.2f} | {rms[f]['baseline']['coup']:.2f} | {rms[f]['4 layers']['coup']:.2f} |"
    for f in ("ring-ip", "CH-oop", "CH-stretch", "other"))
PLAN = "https://github.com/thebreadishard/udacity-capstone-plan"
FOLDER = f"{PLAN}/tree/master/plans/05_delta-probed-ir-pipeline/modules/05_support_predictor"
GLOSSARY = f"{PLAN}/blob/master/plans/05_delta-probed-ir-pipeline/modules/GLOSSARY.md"

TEXT = f"""# Module 05 — can a Transformer learn how a cheap calculation of a molecule's vibrations must be corrected? (Udacity "Deep Learning Systems")

**In one line:** a small Transformer, judged on {R['splits']['test']} molecules it had not seen, learned how far the infrared bands of a cheap
quantum-chemical calculation shift under a second calculation (ring vibrations: {ring['zero']['diag']:.2f} cm⁻¹ off without correction,
{ring['baseline']['diag']:.2f} with it), did not learn the couplings between vibrations at all, and gained nothing consistent from twice the depth.

## The capstone this module belongs to

This repository is one of seven modules (02–08) of my Udacity AI Mastery capstone. The capstone builds a system that
predicts a molecule's infrared spectrum — the frequencies of infrared light it absorbs and emits — for flat carbon-ring
molecules (polycyclic aromatic hydrocarbons, PAHs), the family whose infrared glow astronomers see throughout space:
a neural network corrects a cheap quantum-chemical calculation, and the system states how well each number is known.
Module 02 mapped the predictions that already exist, and Module 03 collected the laboratory measurements they are compared with.
Module 04 asked whether the existing predictions can be improved cheaply by a model that learns their error against the
laboratory; three models could not (mean absolute error 6.49 cm⁻¹ without correction, 6.40 at best). Module 05, this
repository, takes the other route and is the capstone's first neural network: it learns the difference between two
calculations of the same molecule, a target that holds no measurement conditions and no wrongly paired bands. The later
modules generate candidate molecules (06), add an agent that watches the long calculations (07) and join everything
into one pipeline (08). All seven are planned and developed in the capstone's planning repository,
[udacity-capstone-plan]({PLAN}).

## Project description

**Sequence modelling with a Transformer (PyTorch).** A molecule enters as a sequence of tokens, one per vibration of a cheap
calculation. For every pair of vibrations of the same kind the network predicts one element of a correction matrix towards a
second calculation: the diagonal is how far each band shifts, the off-diagonal elements are couplings between vibrations. Task,
split, seeds and the one controlled change were written down before the first run.

*For readers without chemistry:* the colours at which a molecule absorbs infrared light follow from a table of spring stiffnesses
between its atoms (the *Hessian*). A cheap calculation gives that table with systematic errors; an expensive one gets it right but
is affordable only for small molecules. The capstone trains a network to predict the difference between two such tables from the
cheap one, so that the expensive calculation is needed for a few molecules only. In this module both tables are cheap ones (two
variants of density-functional theory, B3LYP and ωB97X): such differences can be computed for hundreds of molecules, and they show
whether the difference can be learned at all before expensive data are spent on it. Each *band* (an absorption at one frequency,
given in the unit cm⁻¹) belongs to one vibration; vibrations are grouped into four *families* (C–H stretch, C–H out-of-plane
bend, ring in-plane, other). The network is judged on molecules it never saw, by the root-mean-square error of its predicted
shifts in cm⁻¹, against two rules that need no learning: the *zero rule* (no correction) and the *family-median rule* (every
vibration gets the typical shift of its family). One-line definitions are in the [glossary]({GLOSSARY}).

**Result** (test molecules, root-mean-square error in cm⁻¹, mean over three seeds; the yardstick is the second calculation, not a
laboratory measurement):

| family | shifts: zero rule | family median | baseline (2 layers) | 4 layers | couplings: zero rule | baseline | 4 layers |
|---|---|---|---|---|---|---|---|
{rows}

- **The band shifts are learned.** The baseline beats both rules in {len(beats)} of the four families; the ring in-plane error falls
  from {ring['zero']['diag']:.2f} to {ring['baseline']['diag']:.2f} cm⁻¹. In the C–H stretch family the family-median rule
  ({stretch['family-median']['diag']:.2f}) is {median_word} the network ({stretch['baseline']['diag']:.2f}): one constant
  already describes that shift.
- **The couplings are not learned.** Both networks stay within {coupling_gap:.2f} cm⁻¹ of the zero rule in every family: they learned
  to predict almost no coupling.
- **Twice the depth brought no consistent gain.** Four layers are better in {len(deeper_better)} and worse in {len(deeper_worse)} of
  the four families, by at most {depth_gap:.2f} cm⁻¹ ({R['parameters']['4 layers']:,} against {R['parameters']['baseline']:,}
  parameters). An earlier execution of the same experiment with the same seeds (8 October 2026, `notebook/results_2026-10-08.json`)
  differs from this one by up to {repeat_gap:.2f} cm⁻¹ in a cell of the table;
  {depth_against_repeat}.
- **The training budget was tight for the baseline.** The cap of {R['epochs']} epochs, not early stopping, ended {capped} of the
  {len(best)} training runs, all three of the baseline among them.

**What came next:** why the couplings were not learned, and what did learn them, is the subject of the follow-up experiments
of 23 September – 10 October 2026. They are kept as a dated record in `notebook/followups.ipynb`, outside the graded
experiment, and the report tells them in one section (*What Followed*).

**What I built:** a notebook that loads and inspects the data, defines and trains the baseline and the one changed
configuration, and evaluates both (`notebook/deep_learning.ipynb`); the model code it imports and prints in full
(`m05/deltah_model.py`); and the Deep Learning Systems Analysis Report (`module_summary.pdf`).

**Dataset:** `data/corpus_release/{R['release']}` — my own corpus of computed molecular force fields: **{R['n_modes_total']:,}
samples (vibrations) in {R['n_molecules']} molecules**, each molecule with its Hessian at two levels of density-functional theory
(B3LYP/6-31G* and ωB97X/6-31G*) on the same geometry. A sample is one vibration: a token of 23 numbers from the cheap
calculation, with its row of the correction matrix as the label. The split is by molecule ({R['splits']['train']} training,
{R['splits']['val']} validation, {R['splits']['test']} test), because the vibrations of one molecule are strongly correlated. The data
are the output of the quantum-chemistry program psi4 for real molecules: computed reference data of the kind this field
publishes and trains on, not drawn from a generative model and not AI-generated. They are public in this repository and in the
planning repository ([data folder]({FOLDER}/data/corpus_release)), under the Creative Commons Attribution 4.0 licence
([LICENSE-DATA.md]({PLAN}/blob/master/LICENSE-DATA.md)), which allows academic use. They were not used in my earlier capstone
projects, which used NASA's PAH database and laboratory spectra from NIST. In the Transformer's sense a molecule is one sequence and
a vibration one labelled token, as a word is in the token-level labelling of a text.

## How to run the project

```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebook/deep_learning.ipynb
```

The pinned versions need Python 3.14. The notebook was made and tested with Python 3.14.6 on Windows 11, on the CPU. It downloads
nothing. The stored run, of {run_date}, took about {minutes} minutes on a laptop: it trains two configurations with three seeds each.
It used eight CPU threads, set with the environment variable `M05_THREADS`; without that variable the notebook uses two threads and
takes longer.

The command runs every cell top to bottom and stores the outputs in the notebook file; it also writes `notebook/results.json` and
the figures in `notebook/figures/` again. Repeated in the same environment, the stored run reproduced itself exactly. The execution of
8 October 2026, with the same recipe and seeds but in another Python environment, did not: it gave {old_ring:.2f} cm⁻¹ for the ring
in-plane shifts where the stored run gives {ring['baseline']['diag']:.2f}, the two differ by up to {repeat_gap:.2f} cm⁻¹ elsewhere in
the table, and the best epochs of the four-layer runs moved from {', '.join(map(str, old_epochs))} to {', '.join(map(str, new_epochs))}.
I did not establish what in the environment causes the difference, so a run on another machine can differ by as much. The two closing
text cells of the notebook (5.1 and 6) are text written from the stored run's numbers; they do not change when the notebook is run again.

For a check of the pipeline in a few minutes, run three epochs with one seed into a copy, which leaves the stored notebook, its
results and its figures untouched (the copy's results go to `results_quick.json`, its figures to `figures_quick/`; its closing cells
still show the stored run's text):

```bash
M05_QUICK=1 jupyter nbconvert --to notebook --execute --output deep_learning.quick.ipynb notebook/deep_learning.ipynb
```

On Windows PowerShell, set the variable first with `$env:M05_QUICK = "1"`. To step through the cells in a browser instead,
install the notebook interface as well (`pip install notebook`; it is not in `requirements.txt`) and open the file with
`jupyter notebook notebook/deep_learning.ipynb`.

The notebook needs only the files in this repository; before submission it was executed in full in a fresh clone, with nothing
else present. `requirements.txt` was created with `pip freeze > requirements.txt` in a new virtual environment that holds only
what the notebook needs: PyTorch (the CPU build that `pip` installs on Windows), NumPy, pandas and Matplotlib, nbconvert and
ipykernel to execute it, and what those install. The stored outputs of the notebook come from a run in that environment.

`notebook/followups.ipynb` is a record and does not run by itself: its cells were executed as the continuation of the main
notebook's run of 8 October 2026 and use that run's variables. Its first cell says how to read it.

### Where the data come from

The corpus release was built by `m05/build_release.py` from the Hessians my capstone computed for each molecule with psi4.
That builder, the scripts that ran the calculations, `notebook/make_notebook.py` (writes and executes the notebook),
`make_summary.py` (builds the report), the recipe that was fixed before the first run (`RECIPE.md`), the records and later
corpus releases the follow-up record names, and `PROVENANCE.md` (the dated history of every step) stay in the capstone's planning
repository, in the module's folder [`modules/05_support_predictor`]({FOLDER}). Every input file of the release is listed with its
SHA-256 checksum in `data/corpus_release/{R['release'].replace('.npz', '_manifest.json')}`.

## Use of AI assistance

All code and text of this module — the notebook, the model code, the scripts that made its data, this README and the written report — were written with Claude (Anthropic), an AI assistant, under my direction. I typed none of the code by hand. What is mine: the question, the choice of the data, the recipe and the decisions along the way, and the review of the code, the outputs and the text. Every number traces to a named script and commit, and the text was revised against the notebook's actual outputs. The data are quantum-chemical calculations my capstone ran itself, not AI-generated.

## Files

- `notebook/deep_learning.ipynb` — the graded experiment: Setup · Load and inspect · Baseline model · Training · Controlled
  comparison · Evaluation (with a reading of the comparison) · Summary.
- `m05/deltah_model.py` — the model the notebook imports and prints.
- `data/corpus_release/` — the dataset and its manifest of checksums.
- `notebook/results.json` — the metrics the report's table and text and the notebook's closing cells are built from.
- `notebook/figures/` — the four figures the notebook writes; the report shows three of them.
- `module_summary.pdf` — the Deep Learning Systems Analysis Report in the Udacity APA 7 template.
- `notebook/followups.ipynb` — the dated record of the follow-up experiments (sections 7–12.7), with its stored outputs;
  `notebook/results_2026-10-08.json` — the main run those follow-ups continued from.
- `requirements.txt` — the pinned environment.
- `SUBMISSION.txt` — the list of files this repository holds.

## Repository

Submitted as the public repository `udacity-deep-learning-systems`, on its one branch `main`. Its commit history is this
module's own, carried over from the capstone's planning repository [udacity-capstone-plan]({PLAN}), where the module lives as
`plans/05_delta-probed-ir-pipeline/modules/05_support_predictor/`. The last commit on `main` keeps only the files listed in
`SUBMISSION.txt`.
"""
target = MODULE / "README.md"
tmp = target.with_suffix(".md.tmp")
tmp.write_text(TEXT, encoding="utf-8", newline="\n")
os.replace(tmp, target)
print(f"README.md written: {len(TEXT.split())} words; run time {minutes} min; coupling gap {coupling_gap:.2f}; depth gap {depth_gap:.2f}; best epochs {best}")
