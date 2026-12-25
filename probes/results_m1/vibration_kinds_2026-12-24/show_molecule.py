"""TASKS 472: the trial rule's bands of one molecule, counted per band and listed for the C-H out-of-plane window.

Usage: python show_molecule.py <corpus molecules folder> <id> [<id> ...]
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import count_kinds as CK


def main() -> None:
    corpus = Path(sys.argv[1])
    for name in sys.argv[2:]:
        mol = CK.load(corpus / name)
        named = CK.bands(mol)
        print(f"{name}: {len(mol.symbols)} atoms, {len(named)} modes")
        for band, count in Counter(named).items():
            print(f"  {count:3d}  {band}")
        window = [f"{w:.0f}:{'oop' if b.startswith('C-H out') else 'x'}" for w, b in zip(mol.wavenumbers, named, strict=True) if 380 < w < 1060]
        print("  380-1060 cm-1:", " ".join(window))


if __name__ == "__main__":
    main()
