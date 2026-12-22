"""TASKS 49, 21 Dec 2026: the three pure PAHs above 42 carbon atoms of the size test, as one host's batch of optimisation jobs.

The user, 21 December ('De drie tot C54'): circumpyrene C42H16, dicoronylene C48H20 and circumcoronene C54H18, at the DFT level
only and never trained on. Each is found in PAHdb v4.00 by its carbon skeleton against PubChem's structure for the name
(connectivity SMILES fetched 21 Dec 2026), the way `probes/large_pah_select.py` found the four shape molecules; the formula alone
does not identify a molecule. The jobs are `probes/large_pah_jobs.job`'s: the corpus deck's B3LYP/6-31G* optimisation from
PAHdb's B3LYP/4-31G geometry, layer T, the id from the carbon skeleton.

    python probes/results_m1/size_test_2026-12-21/build_size_test.py --host dft354 --server-root /root/size49/molecules
        → <this folder>/<host>/molecules/<id>/job.json, <host>/ids.txt (smallest first), selection.json
From Git Bash set MSYS_NO_PATHCONV=1: it rewrites an argument that starts with a slash.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from rdkit import Chem

HERE = Path(__file__).resolve().parent
PROBES = HERE.parent.parent
PLAN = PROBES.parent
sys.path.insert(0, str(PROBES))
import large_pah_jobs  # noqa: E402  (probes are not a package)
import large_pah_select  # noqa: E402

LAYER = "T"
PUBCHEM = {   # name: (CID, formula, connectivity SMILES), PubChem PUG REST by name, 21 Dec 2026
    "circumpyrene": (21083032, "C42H16",
                     "C1=CC2=CC3=C4C5=C(C=C3)C=C6C=CC7=C8C6=C5C9=C3C4=C2C2=C1C=CC1=CC4=C(C3=C12)C1=C(C=C4)C=C(C8=C19)C=C7"),
    "dicoronylene": (636081, "C48H20",
                     "C1=CC2=C3C4=C1C=CC5=C4C6=C(C=C5)C=C7C8=CC9=C1C4=C(C=CC5=C4C4=C(C=C5)C=CC5=CC(=C8C1=C54)C1=C7C6=C3C(=C1)C=C2)C=C9"),
    "circumcoronene": (25137954, "C54H18",
                       "C1=CC2=CC3=C4C5=C6C7=C(C=CC8=CC9=C%10C%11=C(C=C9)C=C9C=CC%12=C%13C9=C%11C9=C%11C%13=C%13C(=C%12)C=CC%12=C%13C%13"
                       "=C%11C(=C4C2=C%13C1=C%12)C6=C9C%10=C87)C=C5C=C3"),
}
FUNCTIONS_631GS = {"C": 15, "H": 2}


def atom_count(formula: str) -> int:
    carbons, hydrogens = formula[1:].split("H")
    return int(carbons) + int(hydrogens)


def pahdb_species(xml_path: str, sizes: frozenset[int]):
    """Neutral closed-shell species of carbon and hydrogen with one of `sizes` atoms and no CH2 or CH3, as large_pah_select reads them."""
    for _, element in ET.iterparse(xml_path, events=("end",)):
        if not element.tag.endswith("specie"):
            continue
        get = {child.tag.split("}")[-1]: child for child in element}
        try:
            charge = int(get["charge"].text)
            method = get["method"].text.strip()
            saturated = sum(int(get[key].text) for key in ("n_ch2", "n_ch3") if key in get)
            atoms = [{child.tag.split("}")[-1]: child.text for child in atom} for atom in get["geometry"]]
        except (KeyError, AttributeError, ValueError):
            element.clear()
            continue
        numbers = [int(atom["type"]) for atom in atoms]
        if charge == 0 and method == "RB3LYP" and saturated == 0 and set(numbers) == {1, 6} and len(numbers) in sizes:
            yield {"uid": int(element.get("uid")), "formula": get["formula"].text.strip(),
                   "symbols": ["H" if number == 1 else "C" for number in numbers],
                   "xyz": [[float(atom["x"]), float(atom["y"]), float(atom["z"])] for atom in atoms]}
        element.clear()


def select(xml_path: str) -> dict[str, dict]:
    """Each named molecule's PAHdb entry (the lowest uid with its skeleton); a name without an entry, or a formula that differs, stops."""
    wanted = {large_pah_select.skeleton(Chem.MolFromSmiles(smiles)): name for name, (_, _, smiles) in PUBCHEM.items()}
    if len(wanted) != len(PUBCHEM):
        raise SystemExit("two of the named molecules share a carbon skeleton")
    found: dict[str, list[dict]] = {name: [] for name in PUBCHEM}
    for entry in pahdb_species(xml_path, frozenset(atom_count(formula) for _, formula, _ in PUBCHEM.values())):
        entry["skeleton"] = large_pah_select.skeleton_from_xyz(entry["symbols"], entry["xyz"])
        if entry["skeleton"] in wanted:
            found[wanted[entry["skeleton"]]].append(entry)
    chosen = {}
    for name, hits in found.items():
        if not hits:
            raise SystemExit(f"{name}: no PAHdb entry with its skeleton")
        hits.sort(key=lambda entry: entry["uid"])
        cid, formula, _ = PUBCHEM[name]
        if hits[0]["formula"] != formula:
            raise SystemExit(f"{name}: PAHdb uid {hits[0]['uid']} is {hits[0]['formula']}, PubChem's is {formula}")
        chosen[name] = dict(hits[0], name=name, cid=cid, pahdb_entries=[entry["uid"] for entry in hits],
                            functions=sum(FUNCTIONS_631GS[symbol] for symbol in hits[0]["symbols"]))
    return chosen


def write_json(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(record, indent=1), encoding="utf-8")
    os.replace(temporary, path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--host", required=True, help="the host's name; the batch goes to <this folder>/<host>")
    parser.add_argument("--server-root", required=True, help="absolute folder on the host that will hold <id>/")
    parser.add_argument("--threads", type=int, default=32)
    parser.add_argument("--memory-gb", type=int, default=64)
    parser.add_argument("--xml", default=None, help="PAHdb's theoretical database, v4.00 (default: the copy of module 02)")
    args = parser.parse_args(argv)
    if not args.server_root.startswith("/") or ":" in args.server_root:
        raise SystemExit(f"--server-root {args.server_root!r} is not an absolute server path (Git Bash: set MSYS_NO_PATHCONV=1)")
    xml_path = args.xml or glob.glob(str(PLAN / "modules" / "02_opponent_atlas" / "data" / "pahdb-complete-theoretical-v4.00_*.xml"))[0]
    batch = HERE / args.host
    if batch.exists():
        raise SystemExit(f"{batch} exists: a batch is never built over another")
    with open(large_pah_jobs.DECK, encoding="utf-8") as handle:
        deck = dict(json.load(handle), threads=args.threads, memory_gb=args.memory_gb)
    chosen = select(xml_path)
    ordered = sorted(chosen.values(), key=lambda entry: entry["functions"])
    ids = []
    for entry in ordered:
        job = large_pah_jobs.job(entry, LAYER, args.server_root, deck)
        job["out_dir"] = f"{args.server_root.rstrip('/')}/{job['id']}"       # a server path, whatever this machine's separator
        write_json(batch / "molecules" / job["id"] / "job.json", job)
        ids.append(job["id"])
        entry["id"] = job["id"]
        print(f"{job['id']}  {entry['formula']:8s} {len(entry['symbols'])} atoms, {entry['functions']} functions, "
              f"PAHdb {entry['uid']} of {entry['pahdb_entries']}  {entry['name']}")
    (batch / "ids.txt").write_text("# TASKS 49, the size test of 21 Dec 2026: three pure PAHs above 42 carbon atoms, smallest first\n"
                                   + "".join(f"{mol_id}\n" for mol_id in ids), encoding="utf-8", newline="\n")
    write_json(HERE / "selection.json", {"pahdb_xml": os.path.basename(xml_path), "molecules": {e["name"]: e for e in ordered}})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
