"""Check the quota candidates' structures against PubChem by name (TASKS 306, 20 Dec 2026): our SMILES and PubChem's must be the
same molecule (RDKit canonical SMILES, stereo-free). Writes pubchem_check.tsv beside this script.

    python pubchem_check.py
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from rdkit import Chem, RDLogger
from rdkit.Chem.rdMolDescriptors import CalcMolFormula

RDLogger.DisableLog("rdApp.*")
HERE = Path(__file__).resolve().parent
URL = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{}/property/SMILES,MolecularFormula/JSON"
CANDIDATES = {   # our name: (the name asked of PubChem, our SMILES)
    "benzo[c]phenanthrene": ("benzo[c]phenanthrene", "c1ccc2c(c1)ccc1ccc3ccccc3c12"),
    "benzo[ghi]fluoranthene": ("benzo[ghi]fluoranthene", "c1cc2ccc3ccc4cccc5c4c3c2c5c1"),
    "benzo[a]pyrene": ("benzo[a]pyrene", "c1ccc2c(c1)cc1ccc3cccc4ccc2c1c34"),
    "benzo[e]pyrene": ("benzo[e]pyrene", "c1ccc2c(c1)c1cccc3ccc4cccc2c4c13"),
    "perylene": ("perylene", "c1cc2cccc3c4cccc5cccc(c(c1)c23)c54"),
    "benzo[b]fluoranthene": ("benzo[b]fluoranthene", "c1ccc2c(c1)cc1c3ccccc3c3cccc2c13"),
    "benzo[j]fluoranthene": ("benzo[j]fluoranthene", "c1ccc2c(c1)ccc1c2-c2cccc3cccc-1c23"),
    "benzo[k]fluoranthene": ("benzo[k]fluoranthene", "c1ccc2cc3c(cc2c1)-c1cccc2cccc-3c12"),
    "corannulene": ("corannulene", "c1cc2ccc3ccc4ccc5ccc1c1c2c3c4c51"),
    "benzo[ghi]perylene": ("benzo[ghi]perylene", "c1cc2ccc3ccc4ccc5cccc6c(c1)c2c3c4c56"),
    "anthanthrene": ("anthanthrene", "c1cc2ccc3cc4cccc5ccc6cc(c1)c2c3c6c54"),
    "indeno[1,2,3-cd]pyrene": ("indeno[1,2,3-cd]pyrene", "c1ccc2c(c1)-c1ccc3ccc4cccc5cc-2c1c3c45"),
    "pentacene": ("pentacene", "c1ccc2cc3cc4cc5ccccc5cc4cc3cc2c1"),
    "picene": ("picene", "c1ccc2c(c1)ccc1c2ccc2c3ccccc3ccc21"),
    "dibenz[a,h]anthracene": ("dibenz[a,h]anthracene", "c1ccc2c(c1)ccc1cc3c(ccc4ccccc43)cc21"),
    "dibenz[a,c]anthracene": ("dibenz[a,c]anthracene", "c1ccc2cc3c4ccccc4c4ccccc4c3cc2c1"),
    "coronene": ("coronene", "c1cc2ccc3ccc4ccc5ccc6ccc1c1c2c3c4c5c61"),
    "1,4-anthraquinone": ("1,4-anthraquinone", "O=C1C=CC(=O)c2cc3ccccc3cc12"),
    "1,2-anthraquinone": ("1,2-anthraquinone", "O=C1C=Cc2cc3ccccc3cc2C1=O"),
    "pyrene-4,5-dione": ("pyrene-4,5-dione", "O=C1C(=O)c2cccc3ccc4cccc1c4c23"),
    "1-indenone": ("1H-inden-1-one", "O=C1C=Cc2ccccc12"),
    "2-indanone": ("2-indanone", "O=C1Cc2ccccc2C1"),
    "1,3-indandione": ("1,3-indandione", "O=C1CC(=O)c2ccccc12"),
    "1-tetralone": ("1-tetralone", "O=C1CCCc2ccccc12"),
    "4,5-benzotropone": ("4,5-benzotropone", "O=c1ccc2ccccc2cc1"),
    "2,3-benzotropone": ("2,3-benzotropone", "O=c1ccccc2ccccc12"),
    "1-acenaphthenone": ("1-acenaphthenone", "O=C1Cc2cccc3cccc1c23"),
    "4H-cyclopenta[def]phenanthren-4-one": ("4H-cyclopenta[def]phenanthren-4-one", "O=C1c2cccc3ccc4cccc1c4c23"),
    "dibenzosuberenone": ("dibenzosuberenone", "O=C1c2ccccc2C=Cc2ccccc12"),
    "benzanthrone": ("benzanthrone", "O=C1c2ccccc2-c2cccc3cccc1c23"),
}


def canonical(smiles: str) -> str | None:
    mol = Chem.MolFromSmiles(smiles)
    return None if mol is None else Chem.MolToSmiles(mol, isomericSmiles=False)


def pubchem(name: str) -> tuple[str, str]:
    """PubChem answered 503 (server busy) to every name on 20 Dec 2026, so the NIH's CACTUS resolver is asked instead."""
    url = f"https://cactus.nci.nih.gov/chemical/structure/{urllib.parse.quote(name)}/smiles"
    request = urllib.request.Request(url, headers={"User-Agent": "structure-check"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        smiles = reply.read().decode("utf-8").strip().splitlines()[0]
    mol = Chem.MolFromSmiles(smiles)
    return smiles, "" if mol is None else CalcMolFormula(mol)


def main() -> None:
    lines = ["name\tverdict\tours\tpubchem\tformula"]
    for name, (asked, ours) in CANDIDATES.items():
        mine = canonical(ours)
        try:
            theirs_raw, formula = pubchem(asked)
            theirs = canonical(theirs_raw)
            verdict = "UNREADABLE OURS" if mine is None else "SAME" if mine == theirs else "DIFFERENT"
        except Exception as error:  # noqa: BLE001  a lookup that fails is reported per molecule, the others continue
            theirs, formula, verdict = "", "", f"LOOKUP FAILED: {type(error).__name__}"
        lines.append(f"{name}\t{verdict}\t{mine}\t{theirs}\t{formula}")
        print(f"{verdict:16s} {name}")
        time.sleep(0.5)
    (HERE / "pubchem_check.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


main()
