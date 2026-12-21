"""Candidates for the list's three unfilled quotas (TASKS 306, 20 Dec 2026): class by the list's own rule, atoms, cc-pVDZ functions,
and whether the corpus or the list already holds the molecule. python quota_candidates.py"""
import csv
import sys
from pathlib import Path

PLAN = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(PLAN / "probes"))
import anchor_ideal_list as L  # noqa: E402
from rdkit import Chem, RDLogger  # noqa: E402

RDLogger.DisableLog("rdApp.*")
CANDIDATES = {
    # aromatic hydrocarbons
    "azulene": "c1ccc2cccc2cc1", "biphenylene": "c1ccc2c(c1)-c1ccccc1-2", "pyracylene": "C1=Cc2ccc3C=Cc4ccc1c2c34",
    "4H-cyclopenta[def]phenanthrene": "C1c2cccc3ccc4cccc1c4c23", "aceanthrylene": "C1=Cc2c3ccccc3cc3cccc1c23",
    "acephenanthrylene": "C1=Cc2cc3ccccc3c3cccc1c23", "benzo[c]phenanthrene": "c1ccc2c(c1)ccc1ccc3ccccc3c12",
    "benzo[ghi]fluoranthene": "c1cc2ccc3ccc4cccc5c1c2c3c45", "cyclopenta[cd]pyrene": "C1=Cc2ccc3ccc4cccc5cc1c2c3c45",
    "benzo[a]pyrene": "c1ccc2c(c1)cc1ccc3cccc4ccc2c1c34", "benzo[e]pyrene": "c1ccc2c(c1)c1cccc3ccc4cccc2c4c13",
    "perylene": "c1cc2cccc3c4cccc5cccc(c(c1)c23)c54", "benzo[b]fluoranthene": "c1ccc2c(c1)cc1c3ccccc3c3cccc2c13",
    "benzo[k]fluoranthene": "c1ccc2cc3c(cc2c1)-c1cccc2cccc-3c12", "corannulene": "c1cc2ccc3ccc4ccc5ccc1c1c2c3c4c51",
    "benzo[ghi]perylene": "c1cc2ccc3ccc4ccc5cccc6c(c1)c2c3c4c56", "anthanthrene": "c1cc2ccc3cc4cccc5ccc6cc(c1)c2c3c6c54",
    "pentacene": "c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1", "picene": "c1ccc2c(c1)ccc1c2ccc2c3ccccc3ccc21",
    "dibenz[a,h]anthracene": "c1ccc2c(c1)ccc1cc3c(ccc4ccccc43)cc21", "coronene": "c1cc2ccc3ccc4ccc5ccc6ccc1c1c2c3c4c5c61",
    "ovalene": "c1cc2ccc3cc4ccc5ccc6ccc7cc8ccc1c1c2c3c2c4c5c6c7c2c81",
    # quinones
    "1,4-anthraquinone": "O=C1C=CC(=O)c2cc3ccccc3cc12", "5,12-tetracenequinone": "O=C1c2ccccc2C(=O)c2cc3ccccc3cc12",
    "pyrene-4,5-dione": "O=C1C(=O)c2cccc3ccc4cccc1c4c23", "2,6-naphthoquinone": "O=C1C=Cc2cc(=O)ccc2=C1",
    "benz[a]anthracene-7,12-dione": "O=C1c2ccccc2C(=O)c2c1ccc1ccccc21", "1,2-anthraquinone": "O=C1C=Cc2cc3ccccc3cc2C1=O",
    # ring ketones
    "1-tetralone": "O=C1CCCc2ccccc12", "2-indanone": "O=C1Cc2ccccc2C1", "1-indenone": "O=C1C=Cc2ccccc12",
    "1-acenaphthenone": "O=C1Cc2cccc3cccc1c23", "benzanthrone": "O=C1c2ccccc2-c2cccc3cccc1c23",
    "4H-cyclopenta[def]phenanthren-4-one": "O=C1c2cccc3ccc4cccc1c4c23", "dibenzosuberenone": "O=C1c2ccccc2C=Cc2ccccc12",
    "benzo[a]fluoren-11-one": "O=C1c2ccccc2-c2ccc3ccccc3c12", "benzo[b]fluoren-11-one": "O=C1c2ccccc2-c2cc3ccccc3cc12",
    "benzo[c]fluoren-7-one": "O=C1c2ccccc2-c2c1ccc1ccccc21", "4,5-benzotropone": "O=c1ccc2ccccc2cc1",
    "2,3-benzotropone": "O=c1ccccc2ccccc12", "1,3-indandione": "O=C1CC(=O)c2ccccc12", "2-tetralone": "O=C1CCc2ccccc2C1",
}


def main() -> None:
    with L.AP.MANIFEST.open(encoding="utf-8", newline="") as handle:
        corpus = {}
        for row in csv.DictReader(handle):
            mol = Chem.MolFromSmiles(row["smiles"]) if row["smiles"] else None
            if mol is not None:
                corpus.setdefault(Chem.MolToSmiles(mol), row["status"])
    listed = {Chem.MolToSmiles(Chem.MolFromSmiles(s)) for s in L.NEW_ENTRIES.values()}
    for name, smiles in CANDIDATES.items():
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            print(f"UNREADABLE {name} {smiles}")
            continue
        canonical = Chem.MolToSmiles(mol)
        formula = Chem.rdMolDescriptors.CalcMolFormula(mol)
        atoms = Chem.AddHs(mol).GetNumAtoms()
        where = "listed" if canonical in listed else f"corpus:{corpus[canonical]}" if canonical in corpus else "new"
        print(f"{L.classify(mol)!s:24s} {name:36s} {formula:9s} {atoms:3d} atoms {L.AP.basis_functions(smiles):4d} fn  {where}")


main()
