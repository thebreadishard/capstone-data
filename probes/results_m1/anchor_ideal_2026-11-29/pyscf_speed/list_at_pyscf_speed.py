"""The ideal list priced with the MP2 gradient at another speed: python list_at_pyscf_speed.py <mp2 seconds> <making.txt> <out dir>.

Uses probes/anchor_ideal_list.py's own functions; only Prices.mp2_seconds differs from its main()."""
import csv
import json
import sys
from pathlib import Path

PLAN = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(PLAN / "probes"))
import anchor_ideal_list as L  # noqa: E402
from rdkit import RDLogger  # noqa: E402

seconds, making, out = float(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
RDLogger.DisableLog("rdApp.*")
plan, prices = L.ListPlan(), L.Prices(mp2_seconds=seconds)
with open(L.AP.MANIFEST, newline="", encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))
have = L.what_we_have(json.loads(L.REGISTRY.read_text(encoding="utf-8"))["anchors"], making.read_text(encoding="utf-8").split(),
                      {r["id"] for r in rows})
chosen = L.choose(L.pool(rows, prices, have), plan, have)
out.mkdir(parents=True, exist_ok=True)
L.write_text(out / "ideal_list.tsv", L.table(chosen, have))
ids = {c.mol_id for members in chosen.values() for c in members}
old = {r["id"] for r in csv.DictReader(open(PLAN / "probes/results_m1/anchor_ideal_2026-11-28/ideal_list.tsv", encoding="utf-8"), delimiter="\t")}
print(f"mp2 gradient {seconds:g} s at the reference size: {len(ids)} chosen, {len(ids & old)} the same molecules as the list of 28 Nov")
