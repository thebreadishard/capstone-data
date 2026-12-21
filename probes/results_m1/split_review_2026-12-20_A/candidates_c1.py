"""Per candidate ring system for a test set c1: pool molecules with it as a whole fused system, analogues and larger systems."""
import contextlib
import io
import sys
from collections import Counter
from pathlib import Path

from rdkit import Chem

sys.path.insert(0, str(Path(__file__).parent))
with contextlib.redirect_stdout(io.StringIO()):
    import split_review as R

CAND = {"dibenzothiophene": "c1ccc2c(c1)sc1ccccc12", "dibenzofuran": "c1ccc2c(c1)oc1ccccc12", "carbazole": "c1ccc2c(c1)[nH]c1ccccc12",
        "quinoxaline": "c1ccc2nccnc2c1", "pyrene": "c1cc2ccc3cccc4ccc(c1)c2c34", "azulene": "c1ccc2cccc2cc1",
        "acridine": "c1ccc2nc3ccccc3cc2c1", "phenanthridine": "c1ccc2c(c1)cnc1ccccc12", "acenaphthylene": "C1=Cc2cccc3cccc1c23",
        "anthracene": "c1ccc2cc3ccccc3cc2c1", "phenazine": "c1ccc2nc3ccccc3nc2c1", "indole": "c1ccc2[nH]ccc2c1",
        "benzothiophene": "c1ccc2sccc2c1", "benzofuran": "c1ccc2occc2c1", "perylene": "c1cc2cccc3c4cccc5cccc(c(c1)c23)c54"}
pool = R.pool
print(f"pool {len(pool)}")
print("name | whole system (typed) by layer | same ring graph, other elements | larger fused system containing the graph | NN-median of the "
      "would-be test molecules against the remaining pool")
for name, smi in CAND.items():
    q = Chem.MolFromSmiles(smi)
    t, c = R.main_skeleton(q, True), R.main_skeleton(q, False)
    generic = Chem.MolFromSmarts(Chem.MolToSmarts(Chem.MolFromSmiles(c)).replace("#6", "*").replace("-", "~"))
    whole = [i for i in pool if t in R.all_skeletons(R.M[i], True)]
    analog = [i for i in pool if c in R.all_skeletons(R.M[i], False) and i not in whole]
    larger = [i for i in pool if R.M[i].HasSubstructMatch(generic) and c not in R.all_skeletons(R.M[i], False)]
    rest = [i for i in pool if i not in whole]
    rfp = [R.fp(R.M[i]) for i in rest]
    nn = sorted(max(R.DataStructs.BulkTanimotoSimilarity(R.fp(R.M[i]), rfp)) for i in whole)
    med = f"{nn[len(nn) // 2]:.2f}" if nn else "-"
    print(f"{name} | {len(whole)} {dict(Counter(R.layer[i] for i in whole))} | {len(analog)} "
          f"{Counter(R.man[i]['name'].split('+')[0] for i in analog).most_common(4)} | {len(larger)} "
          f"{Counter(R.man[i]['name'].split('+')[0] for i in larger).most_common(5)} | {med}")
S = Chem.MolFromSmarts("[s,S;R]")
s_ring = [i for i in pool if R.M[i].HasSubstructMatch(S)]
print("pool molecules with S in a ring:", len(s_ring), Counter(R.sk_t[i] for i in s_ring).most_common())
nh = Chem.MolFromSmarts("[nH]")
print("pool molecules with ring NH:", sum(R.M[i].HasSubstructMatch(nh) for i in pool))
print("pool hydrocarbons with >= 4 rings:", Counter(R.man[i]["name"].split("+")[0] for i in pool
                                                    if R.rdMolDescriptors.CalcNumRings(R.M[i]) >= 4).most_common())
