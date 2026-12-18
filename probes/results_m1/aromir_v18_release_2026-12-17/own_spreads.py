"""Each stored molecule's largest own spread and licensed band count on v1.5 and v1.8, as aromir's certificate measures it.

    python own_spreads.py <aromir checkout>

Builds the certificate the way tests/test_own_spread.py's `_record` does, with the release named, for the molecules that file
measures; a release whose networks read symmetrized molecules gets each molecule's symmetric copy, as `aromir spectrum` gives
it (`pipeline.as_read`), so the spread is the one a certificate prints. Read-only; stored Hessians, no quantum chemistry.
"""
import importlib.util
import sys
from pathlib import Path

from aromir import admission, certificate, release, symmetry

checkout = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(checkout / "tests"))
spec = importlib.util.spec_from_file_location("own", checkout / "tests" / "test_own_spread.py")
own = importlib.util.module_from_spec(spec)
sys.modules["own"] = own  # its dataclasses look their module up there
spec.loader.exec_module(own)

for version in ("v1.5", "v1.8"):
    loaded = release.load(release.bundled().parent / version)
    for name in own.LARGEST_CM:
        smiles, molecule, hessian = own._molecule(name)
        if loaded.reads_symmetrized:
            molecule, hessian = symmetry.symmetrized_molecule(molecule, hessian)
        admitted = admission.admit(admission.read(smiles))
        record = certificate.build(admitted, molecule, own._low(hessian), loaded.corrections(molecule, hessian), loaded)
        bands = record["bands"]
        spreads = [b["own_spread_cm"] for b in bands if b.get("own_spread_cm") is not None]
        licensed = sum(1 for b in bands if b["licensed"])
        print(f"{version} {name}: largest own spread {max(spreads):.2f} cm-1, licensed {licensed} of {len(bands)}", flush=True)
