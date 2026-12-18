"""TASKS 436: how many molecules of v1.8's pools hold F or Cl (training.json: release pool; measurement.json: pool
without the test sets; their difference: the molecules only the release networks saw, the test sets among them)."""
import json
import sys
from pathlib import Path

from rdkit import Chem

REL = Path("C:/Users/thebr/Documents/aromir-main-run/src/aromir/releases/v1.8")


def halogens(smiles: str) -> set[str]:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise SystemExit(f"unparsable SMILES {smiles}")
    return {a.GetSymbol() for a in mol.GetAtoms()} & {"F", "Cl"}


def summary(name: str, smiles: list[str]) -> None:
    sets = [halogens(s) for s in smiles]
    f = sum("F" in h for h in sets)
    cl = sum("Cl" in h for h in sets)
    either = sum(bool(h) for h in sets)
    print(f"{name}: {len(smiles)} molecules; F {f}, Cl {cl}, F or Cl {either} ({100 * either / len(smiles):.1f} %)")


def main() -> None:
    release = json.loads((REL / "training.json").read_text(encoding="utf-8"))["trained_smiles"]
    measure = json.loads((REL / "measurement.json").read_text(encoding="utf-8"))["trained_smiles"]
    summary("release pool (training.json)", release)
    summary("measurement pool (measurement.json)", measure)
    only_release = sorted(set(release) - set(measure))
    summary("only in the release pool (test sets and the like)", only_release)
    for s in only_release:
        if halogens(s):
            print("  ", s)


if __name__ == "__main__":
    sys.exit(main())
