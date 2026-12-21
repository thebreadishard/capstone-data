"""The two structures CACTUS does not know by our name (20 Dec 2026): 2,3-benzotropone against CACTUS's SMILES for
5H-benzo[7]annulen-5-one, and corannulene by its invariants (C20H10, one five-ring inside five six-rings, three atom classes)."""
from collections import Counter

from rdkit import Chem
from rdkit.Chem.rdMolDescriptors import CalcMolFormula

ours = Chem.MolFromSmiles("O=c1ccccc2ccccc12")
theirs = Chem.MolFromSmiles("O=C1C=CC=Cc2ccccc12")
same = Chem.MolToInchi(ours) == Chem.MolToInchi(theirs)
print("2,3-benzotropone", CalcMolFormula(ours), CalcMolFormula(theirs), "SAME" if same else "DIFFERENT", Chem.MolToInchi(ours))
cor = Chem.MolFromSmiles("c1cc2ccc3ccc4ccc5ccc1c1c2c3c4c51")
ranks = list(Chem.CanonicalRankAtoms(cor, breakTies=False))
sizes = Counter(ranks)
print("corannulene", CalcMolFormula(cor), "rings", sorted(len(r) for r in cor.GetRingInfo().AtomRings()),
      "(class size, H):", sorted({(sizes[r], a.GetTotalNumHs()) for r, a in zip(ranks, cor.GetAtoms(), strict=True)}))
