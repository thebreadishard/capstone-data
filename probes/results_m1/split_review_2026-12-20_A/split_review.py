"""Read-only review of the proof split: reconstructs the training pool from the files and compares it with the test sets."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import AllChem, rdMolDescriptors
from rdkit.Chem.MolStandardize import rdMolStandardize

RDLogger.DisableLog("rdApp.*")
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".") / "modules" / "05_support_predictor"
CORPUS = ROOT / "corpus"


def ids_of(path):
    return [ln.split()[0] for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]


def sha(s):
    return hashlib.sha1(s.encode()).hexdigest()


man = {}
with (CORPUS / "manifest.csv").open(newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        man[r["id"]] = r
folders = sorted(p.name for p in (CORPUS / "molecules_symmetrized").iterdir() if p.is_dir())
import json  # noqa: E402  the loader's layer is result.json's, the prefix only where that is absent

layer, imaginary, analytic = {}, set(), set()
MS = CORPUS / "molecules_symmetrized"
for i in folders:
    rj = MS / i / "result.json"
    r = json.loads(rj.read_text(encoding="utf-8")) if rj.exists() else {}
    layer[i] = r.get("layer", "A2" if i.startswith("A2_") else "A")
    if r.get("n_imaginary_b3lyp", 0) or r.get("n_imaginary_wb97x", 0):
        imaginary.add(i)
    if (MS / i / "hessian_b3lyp_analytic.npz").exists() and (MS / i / "hessian_wb97x_analytic.npz").exists():
        analytic.add(i)
print("prefix != result.json layer:", [(i, layer[i]) for i in folders if layer[i] != i.split("_")[0]][:20])
print("imaginary (dropped by the loader):", len(imaginary), sorted(imaginary)[:10], "| with analytic pair:", len(analytic))
folders = [i for i in folders if i not in imaginary]
b_code = [i for i in folders if layer[i] == "A2" and man[i]["name"].split("+")[0] in ("fluorene", "fluoranthene")]
print("hold-out (b) as the code holds it (A2, core fluorene/fluoranthene):", len(b_code), "| with analytic labels:",
      sum(i in analytic for i in b_code))
print("folders per layer:", dict(Counter(layer.values())))
missing = [i for i in folders if i not in man]
print("folders without manifest row:", len(missing), missing[:5])

a8 = ids_of(ROOT / "out" / "holdout_a_clean_2026-10-30.txt")
b30 = ids_of(CORPUS / "holdout_b_no_fluorine_chlorine_2026-12-20.txt")
b_frozen = ids_of(CORPUS / "holdout_b_frozen_2026-10-08.txt")
excl = set(ids_of(CORPUS / "pool_exclude_fluorine_chlorine_2026-12-20.txt"))
hc = set(ids_of(CORPUS / "holdout_c.txt")) if (CORPUS / "holdout_c.txt").exists() else set()
r4 = set(ids_of(CORPUS / "holdout_rung4_test.txt")) if (CORPUS / "holdout_rung4_test.txt").exists() else set()

ids_A = sorted((i for i in folders if layer[i] == "A"), key=sha)
n_a = max(1, math.ceil(0.25 * len(ids_A)))
test_a_code = ids_A[:n_a]
print(f"layer A folders {len(ids_A)}; splits() would hold out {n_a}: {test_a_code}")
print("a8 subset of that:", set(a8) <= set(test_a_code), "| extra held by code:", sorted(set(test_a_code) - set(a8)))
print("b30 subset of frozen b:", set(b30) <= set(b_frozen), len(b_frozen), "| frozen b with folder:", sum(i in layer for i in b_frozen))
print("holdout_c ids", len(hc), "with folder in pool layers", sum(layer.get(i) in {"A", "A2", "B", "P3"} for i in hc),
      "| rung4 ids", len(r4), "with folder in pool layers", sum(layer.get(i) in {"A", "A2", "B", "P3"} for i in r4))


def mol_of(i):
    return Chem.MolFromSmiles(man[i]["smiles"])


def can(i):
    return Chem.MolToSmiles(mol_of(i))


held = set(test_a_code) | set(b_frozen) | set(b_code) | hc | r4
unread = [i for i in b_code if i not in b30 and i not in excl]
print("held (b) molecules without F/Cl that the registered read does not use:", len(unread), "| of them with analytic labels:",
      sum(i in analytic for i in unread), Counter(man[i]["name"].split("+")[0] for i in unread))
print("   ", [(i, man[i]["name"], i in analytic) for i in unread])
print("frozen b ids not in b30:", [(i, man[i]["name"], i in excl, i in imaginary) for i in b_frozen if i not in b30])
pool0 = [i for i in folders if layer[i] in {"A", "A2", "B", "P3"} and i not in held]
print("pool layers minus held:", len(pool0))
pool1 = [i for i in pool0 if i not in excl]
print("minus F/Cl exclude:", len(pool1), "(excluded here:", len(pool0) - len(pool1), ")")
held_keys = {can(i) for i in (set(test_a_code) | set(b_frozen)) if i in man}
twins = [i for i in pool1 if can(i) in held_keys]
print("twins (same canonical SMILES as a held a/b molecule):", len(twins), [(i, man[i]["name"]) for i in twins])
pool = [i for i in pool1 if i not in twins]
print("POOL:", len(pool), dict(Counter(layer[i] for i in pool)))
has_fcl = [i for i in pool if any(a.GetSymbol() in ("F", "Cl") for a in mol_of(i).GetAtoms())]
print("pool molecules that still hold F/Cl:", len(has_fcl))
print("pool elements:", dict(Counter(s for i in pool for s in {a.GetSymbol() for a in mol_of(i).GetAtoms()})))

tests = {"a": a8, "b": b30}
M = {i: mol_of(i) for i in set(pool) | set(a8) | set(b30)}

# ---- duplicates beyond canonical SMILES: InChI, no-stereo, canonical tautomer
te = rdMolStandardize.TautomerEnumerator()


def keys3(m):
    flat = Chem.Mol(m)
    Chem.RemoveStereochemistry(flat)
    try:
        taut = Chem.MolToSmiles(te.Canonicalize(flat))
    except (RuntimeError, ValueError):
        taut = None
    return Chem.MolToInchiKey(m)[:14], Chem.MolToSmiles(flat), taut


pk = defaultdict(list)
for i in pool:
    for k in keys3(M[i]):
        pk[k].append(i)
for s, ids in tests.items():
    for i in ids:
        hits = sorted({j for k in keys3(M[i]) for j in pk.get(k, [])})
        if hits:
            print(f"DUPLICATE/TAUTOMER of test {s} {i} {man[i]['name']} in pool: {[(j, man[j]['name']) for j in hits]}")
print("duplicate check done")

# ---- ring systems
def ring_systems(m):
    ri = m.GetRingInfo()
    ring_bonds = [b for b in m.GetBonds() if b.IsInRing()]
    parent = {a.GetIdx(): a.GetIdx() for a in m.GetAtoms() if a.IsInRing()}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for b in ring_bonds:
        parent[find(b.GetBeginAtomIdx())] = find(b.GetEndAtomIdx())
    groups = defaultdict(list)
    for x in parent:
        groups[find(x)].append(x)
    return list(groups.values()), ri


def skeleton(m, atoms, typed):
    """Canonical SMILES of one ring system: bonds made single, aromaticity dropped; elements kept (typed) or all carbon."""
    rw = Chem.RWMol()
    idx = {}
    for a in atoms:
        idx[a] = rw.AddAtom(Chem.Atom(m.GetAtomWithIdx(a).GetAtomicNum() if typed else 6))
    for b in m.GetBonds():
        u, v = b.GetBeginAtomIdx(), b.GetEndAtomIdx()
        if u in idx and v in idx and b.IsInRing():
            rw.AddBond(idx[u], idx[v], Chem.BondType.SINGLE)
    for a in rw.GetAtoms():
        a.SetNoImplicit(True)
    return Chem.MolToSmiles(rw)


def main_skeleton(m, typed):
    systems, _ = ring_systems(m)
    if not systems:
        return ""
    big = max(systems, key=len)
    return skeleton(m, big, typed)


def all_skeletons(m, typed):
    systems, _ = ring_systems(m)
    return {skeleton(m, s, typed) for s in systems}


sk_t = {i: main_skeleton(M[i], True) for i in M}
sk_c = {i: main_skeleton(M[i], False) for i in M}
pool_sk_t = Counter(sk_t[i] for i in pool)
pool_sk_c = Counter(sk_c[i] for i in pool)

# ---- held-out scaffold relatives in the pool
FLUORENE = Chem.MolFromSmiles("c1ccc2c(c1)Cc1ccccc12")
FLUORANTHENE = Chem.MolFromSmiles("c1ccc2c(c1)-c1cccc3cccc-2c13")
sk_fl, sk_fa = main_skeleton(FLUORENE, False), main_skeleton(FLUORANTHENE, False)
Q = {"fluorene": Chem.MolFromSmarts("*1~*~*~*2~*(~*~1)~*~*1~*~*~*~*~*~1~2"),
     "fluoranthene": Chem.MolFromSmarts("*1~*~*~*2~*(~*~1)~*1~*~*~*3~*~*~*~*~2~*~1~3")}
for name, target in (("fluorene", sk_fl), ("fluoranthene", sk_fa)):
    exact_c = [i for i in pool if target in all_skeletons(M[i], False) and target in all_skeletons(M[i], True)]
    hetero = [i for i in pool if target in all_skeletons(M[i], False) and target not in all_skeletons(M[i], True)]
    contains = [i for i in pool if M[i].HasSubstructMatch(Q[name]) and target not in all_skeletons(M[i], False)]
    byname = [i for i in pool if name in man[i]["name"].lower()]
    print(f"\n== {name}: pool molecules with the identical all-carbon ring system: {len(exact_c)}")
    for i in exact_c:
        print("   ", i, man[i]["name"], man[i]["smiles"])
    print(f"   hetero-analogue ring system (same graph, other elements): {len(hetero)} by layer {dict(Counter(layer[i] for i in hetero))}")
    print("    skeletons:", Counter(sk_t[i] for i in hetero).most_common(8))
    print("    examples:", [(i, man[i]["name"]) for i in hetero[:12]])
    print(f"   larger fused system containing the graph: {len(contains)} by layer {dict(Counter(layer[i] for i in contains))}")
    print("    examples:", [(i, man[i]["name"]) for i in contains[:25]])
    print(f"   pool molecules with '{name}' in the manifest name: {len(byname)}:", [(i, man[i]["name"]) for i in byname[:40]])

# ---- nearest neighbours
def fp(m):
    return AllChem.GetMorganFingerprintAsBitVect(m, 2, 2048)


pfp = [fp(M[i]) for i in pool]
print("\n== nearest neighbour table (Morgan r=2, 2048 bits, Tanimoto)")
print("set | id | name | heavy | NN sim | NN name (id) | n pool >=0.7 | pool same typed ring system | pool same carbon-graph ring system")
nn_all = {}
for s, ids in tests.items():
    for i in ids:
        sims = DataStructs.BulkTanimotoSimilarity(fp(M[i]), pfp)
        k = max(range(len(pool)), key=sims.__getitem__)
        nn_all[i] = sims[k]
        print(f"{s} | {i} | {man[i]['name']} | {M[i].GetNumHeavyAtoms()} | {sims[k]:.2f} | {man[pool[k]]['name']} ({pool[k]}) | "
              f"{sum(x >= 0.7 for x in sims)} | {pool_sk_t[sk_t[i]]} | {pool_sk_c[sk_c[i]]}")
for s, ids in tests.items():
    v = sorted(nn_all[i] for i in ids)
    print(f"set {s}: NN similarity min {v[0]:.2f} median {v[len(v)//2]:.2f} max {v[-1]:.2f}")
# the same statistic inside the pool (each pool molecule against the rest), as the baseline a random split would give
base = []
for k, f in enumerate(pfp):
    sims = DataStructs.BulkTanimotoSimilarity(f, pfp)
    sims[k] = -1
    base.append(max(sims))
base.sort()
print(f"pool-internal NN similarity (what a random split would give): median {base[len(base)//2]:.2f}, "
      f"10th pct {base[len(base)//10]:.2f}, 90th pct {base[9*len(base)//10]:.2f}")
# test-test: set b internal
for s, ids in tests.items():
    f = [fp(M[i]) for i in ids]
    inner = []
    for k in range(len(ids)):
        sims = DataStructs.BulkTanimotoSimilarity(f[k], f)
        sims[k] = -1
        inner.append(max(sims))
    inner.sort()
    print(f"set {s}: nearest neighbour inside the same test set, median {inner[len(inner)//2]:.2f}")

# ---- composition
CARBONYL = Chem.MolFromSmarts("[CX3]=[OX1]")
GROUPS = {"carbonyl C=O": "[CX3]=[OX1]", "nitro": "[N+](=O)[O-]", "nitrile": "C#N", "OH": "[OX2H]", "ether O (non-ring)": "[OX2;!R]([#6])[#6]",
          "amine NH/NH2 (non-ring)": "[NX3;!R;H1,H2]", "SH": "[SX2H]", "thioether (non-ring)": "[SX2;!R]([#6])[#6]", "alkyl CH3": "[CH3]",
          "alkyne": "C#C", "vinyl": "[CX3;!R]=[CX3;!R]", "ring N aromatic": "[n]", "ring O aromatic": "[o]", "ring S aromatic": "[s]",
          "sp3 ring C": "[CX4;R]"}
GQ = {k: Chem.MolFromSmarts(v) for k, v in GROUPS.items()}


def kind(m):
    els = {a.GetSymbol() for a in m.GetAtoms()}
    ring_het = any(a.IsInRing() and a.GetSymbol() != "C" for a in m.GetAtoms())
    if els <= {"C"}:
        base_k = "hydrocarbon"
    elif ring_het:
        base_k = "heteroatom in ring"
    else:
        base_k = "carbocyclic + hetero substituent"
    return base_k


def describe(ids, label):
    n = len(ids)
    print(f"\n-- composition of {label} (n={n})")
    print("  kind:", dict(Counter(kind(M[i]) for i in ids)))
    print("  elements present:", dict(Counter(s for i in ids for s in sorted({a.GetSymbol() for a in M[i].GetAtoms()}))))
    print("  groups:", {k: sum(M[i].HasSubstructMatch(q) for i in ids) for k, q in GQ.items()})
    sizes = Counter()
    for i in ids:
        for r in {len(r) for r in M[i].GetRingInfo().AtomRings()}:
            sizes[r] += 1
    print("  molecules with a ring of size:", dict(sorted(sizes.items())))
    print("  number of rings:", dict(sorted(Counter(rdMolDescriptors.CalcNumRings(M[i]) for i in ids).items())))
    hv = sorted(M[i].GetNumHeavyAtoms() for i in ids)
    print(f"  heavy atoms: min {hv[0]} median {hv[n//2]} max {hv[-1]}; bins", dict(sorted(Counter(min(h // 5 * 5, 30) for h in hv).items())))
    na = sorted(Chem.AddHs(M[i]).GetNumAtoms() for i in ids)
    print(f"  atoms with H: min {na[0]} median {na[n//2]} max {na[-1]}")
    print("  distinct typed main ring systems:", len({sk_t[i] for i in ids}), "| distinct carbon-graph ring systems:", len({sk_c[i] for i in ids}))
    print("  unsubstituted parents (no non-ring heavy atom):", sum(all(a.IsInRing() for a in M[i].GetAtoms()) for i in ids))
    print("  layers:", dict(Counter(layer[i] for i in ids)))


describe(pool, "training pool")
describe(a8, "test a")
describe(b30, "test b")

test_sk_t = {sk_t[i] for i in a8 + b30}
test_sk_c = {sk_c[i] for i in a8 + b30}
print("\npool molecules whose typed main ring system occurs in a test set:", sum(sk_t[i] in test_sk_t for i in pool))
print("pool molecules whose carbon-graph ring system occurs in a test set:", sum(sk_c[i] in test_sk_c for i in pool))
print("top pool typed ring systems (count, in test?):")
for k, c in pool_sk_t.most_common(30):
    ex = next(man[i]["name"] for i in pool if sk_t[i] == k)
    print(f"   {c:4d} {'TEST' if k in test_sk_t else '    '} {k}  e.g. {ex}")
print("distinct typed ring systems in pool:", len(pool_sk_t), "| with >=5 molecules:", sum(c >= 5 for c in pool_sk_t.values()))

# children of set-a parents in the pool
print("\n== set a parents: pool molecules that contain the parent as a substructure (children) ")
for i in a8:
    q = M[i]
    kids = [j for j in pool if M[j].HasSubstructMatch(q)]
    same = [j for j in kids if sk_t[j] == sk_t[i]]
    print(f"  {man[i]['name']}: {len(kids)} pool molecules contain it; {len(same)} of them with it as the whole main ring system; e.g. "
          f"{[man[j]['name'] for j in same[:5]]}")

# substituents of set b and how often the same substituent sits on another core in the pool
print("\n== set b names:", [man[i]["name"] for i in b30])
subs = Counter(man[i]["name"].split("+", 1)[1] if "+" in man[i]["name"] else "?" for i in b30)
pool_subs = Counter(man[i]["name"].split("+", 1)[1] for i in pool if "+" in man[i]["name"])
print("substituent: n in set b / n pool molecules named with it:", {k: (v, pool_subs.get(k, 0)) for k, v in subs.items()})
print("A2 cores in pool:", Counter(man[i]["name"].split("+")[0] for i in pool if layer[i] == "A2").most_common())
