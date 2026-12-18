"""The digests tests/test_order_pins.py pins, under the bundled release's primitive settings (v1.8 since c23230e).

    python order_pins.py <aromir checkout>

Uses the test module's own PINS and `_digest`; prints each SMILES's symbols, primitive counts and digest under the bundled release,
beside the digest pinned now. Read-only; no quantum chemistry.
"""
import importlib.util
import sys
from collections import Counter
from pathlib import Path

from aromir import admission, geometry, release
from aromir.network import primitives

checkout = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("pins", checkout / "tests" / "test_order_pins.py")
pins = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pins)

loaded = release.load(release.bundled())
settings = loaded.recipes[0].inputs.primitives
print(f"v{loaded.network_version}: {settings}", flush=True)
for smiles, symbols, kinds, pinned in pins.PINS:
    start = geometry.start_from_smiles(admission.admit(admission.read(smiles)).smiles)
    built = primitives.build(start, settings)
    counted = dict(Counter(primitives.PRIMITIVE_KINDS[primitives.kind(p)] for p in built.internals))
    print(f"{smiles}: symbols {''.join(start.symbols) == symbols}, counts {counted == kinds} {counted}, "
          f"digest {pins._digest(list(built.internals))} (pinned {pinned})", flush=True)
