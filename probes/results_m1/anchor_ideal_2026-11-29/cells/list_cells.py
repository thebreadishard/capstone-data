"""How the list of 600 falls over the corpus's cells (anchor_plan.cells): python list_cells.py <ideal_list.tsv>."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

PLAN = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(PLAN / "probes"))
import anchor_plan as AP  # noqa: E402
from rdkit import RDLogger  # noqa: E402

RDLogger.DisableLog("rdApp.*")
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"), delimiter="\t"))
fill = json.loads((AP.OUT / "fill_t30.json").read_text(encoding="utf-8"))
all_cells = [tuple(c[0]) for c in fill["per_cell"]]
print("cells of the fill plan:", len(all_cells), "neutral:", sum(c[3] == 0 for c in all_cells), "cation:", sum(c[3] == 1 for c in all_cells))
count, outside = Counter(), 0
for r in rows:
    if not AP.in_domain(r["smiles"], "new"):
        outside += 1
        continue
    for cell in AP.cells(r["smiles"], "new"):
        count[cell] += 1
neutral = [c for c in all_cells if c[3] == 0]
print(f"of the {len(rows)}: {outside} outside the cells' domain (a ring atom other than C or N, or no six-ring); {len(rows) - outside} inside")
print("neutral cells with at least 1 / 10 / 30 list molecules:", sum(count[c] >= 1 for c in neutral), sum(count[c] >= 10 for c in neutral),
      sum(count[c] >= 30 for c in neutral), "of", len(neutral))
print("cells hit that the fill plan does not name:", sorted(c for c in count if c not in all_cells)[:8])
for c in sorted(neutral, key=lambda c: -count[c]):
    print(f"  {c[0]:10s} {c[1]:14s} aza {c[2]!s:5s} {count[c]}")
