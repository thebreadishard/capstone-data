"""The DFT labels still owed for the list of 600: how many molecules, at what price by compute_prices' lane model, and how many
of them are on the corpus fill list (fill_t30.json) anyway. python list_dft_price.py <making.txt>"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

PLAN = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(PLAN / "probes"))
import anchor_ideal_list as L  # noqa: E402
import compute_prices as CP  # noqa: E402
from rdkit import RDLogger  # noqa: E402

RDLogger.DisableLog("rdApp.*")
making = Path(sys.argv[1]).read_text(encoding="utf-8").split()
with open(L.AP.MANIFEST, newline="", encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))
have = L.what_we_have(json.loads(L.REGISTRY.read_text(encoding="utf-8"))["anchors"], making, {r["id"] for r in rows})
chosen = [c for members in L.choose(L.pool(rows, L.Prices(mp2_seconds=100.0), have), L.ListPlan(), have).values() for c in members]
print("statuses of the 600:", dict(Counter("have or making" if c.mol_id in have else c.status for c in chosen)))
owed = [c for c in chosen if c.mol_id not in have and c.status != "done"]
src = CP.Sources()
manifest = CP.read_manifest(src.manifest)
model, lane = CP.label_lane_model(src, manifest)
largest = max(n for n, _ in lane)
rate = CP.MACHINES["CCX53"]["eur_per_hour"]
fill = json.loads(src.fill.read_text(encoding="utf-8"))
fill_ids = set(fill["chosen"])
print(f"lane model: seconds = e^{model[0]:.2f} * atoms^{model[1]:.2f} on {len(lane)} timed molecules, largest {largest:.0f} atoms; "
      f"CCX53 at {rate} EUR/h, four lanes; fill list {len(fill_ids)} ids")


def price(group: list) -> tuple[float, float]:
    hours = sum(CP.power(model, c.atoms) for c in group) / 3600
    return hours, hours / 4 * rate


for label, group in (("all owed", owed), ("  in the corpus, DFT pending", [c for c in owed if c.status != "not in corpus"]),
                     ("  not in the corpus", [c for c in owed if c.status == "not in corpus"]),
                     ("  of which phosphorus", [c for c in owed if c.kind.startswith("phosphorus")]),
                     ("  also on the fill list", [c for c in owed if c.mol_id in fill_ids]),
                     ("  not on the fill list", [c for c in owed if c.mol_id not in fill_ids])):
    if not group:
        print(f"{label}: 0")
        continue
    hours, eur = price(group)
    atoms = sorted(c.atoms for c in group)
    print(f"{label}: {len(group)} molecules, {atoms[0]}-{atoms[-1]} atoms (median {atoms[len(atoms) // 2]}), "
          f"{sum(a > largest for a in atoms)} above the largest timed, {hours:,.0f} lane-hours, EUR {eur:,.0f}")
fill_atoms = [int(manifest[i]["n_atoms"]) for i in fill_ids if i in manifest and manifest[i]["n_atoms"]]
hours = sum(CP.power(model, n) for n in fill_atoms) / 3600
print(f"fill list by the same model: {len(fill_atoms)} molecules, {hours:,.0f} lane-hours, EUR {hours / 4 * rate:,.0f}")
