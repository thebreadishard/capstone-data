"""Write what the list of 600 still owes in DFT: the corpus ids (largest first, the order the label runner wants) and the entries
without a corpus row. python list_dft_owed.py <making.txt> <out dir>"""
import csv
import json
import os
import sys
from pathlib import Path

PLAN = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(PLAN / "probes"))
import anchor_ideal_list as L  # noqa: E402
from rdkit import RDLogger  # noqa: E402

RDLogger.DisableLog("rdApp.*")
making, out = Path(sys.argv[1]).read_text(encoding="utf-8").split(), Path(sys.argv[2])
with open(L.AP.MANIFEST, newline="", encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))
have = L.what_we_have(json.loads(L.REGISTRY.read_text(encoding="utf-8"))["anchors"], making, {r["id"] for r in rows})
chosen = [c for members in L.choose(L.pool(rows, L.Prices(mp2_seconds=100.0), have), L.ListPlan(), have).values() for c in members]
owed = sorted((c for c in chosen if c.mol_id not in have and c.status != "done"), key=lambda c: (-c.atoms, c.mol_id))
corpus = [c for c in owed if c.status != "not in corpus"]
new = [c for c in owed if c.status == "not in corpus"]
done = sorted(c.mol_id for c in chosen if c.mol_id in have or c.status == "done")
out.mkdir(parents=True, exist_ok=True)


def write(name: str, text: str) -> None:
    tmp = out / (name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, out / name)


write("dft_owed_corpus_ids.txt", "".join(f"{c.mol_id}\n" for c in corpus))
write("dft_owed_new.tsv", "name\tsmiles\tclass\tatoms\n" + "".join(f"{c.name}\t{c.smiles}\t{c.kind}\t{c.atoms}\n" for c in new))
write("dft_done_ids.txt", "".join(f"{i}\n" for i in done))
print(f"{len(corpus)} corpus ids owed (atoms {corpus[-1].atoms}-{corpus[0].atoms}), {len(new)} entries without a corpus row, {len(done)} with DFT")
