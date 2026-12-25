"""TASKS 472: per mode between 380 and 1060 cm-1, the share of ring-hydrogen motion along the local ring normal.

Usage: python show_shares.py <corpus molecules folder> <id> [<id> ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

import count_kinds as CK


def main() -> None:
    corpus = Path(sys.argv[1])
    for name in sys.argv[2:]:
        mol = CK.load(corpus / name)
        normals = CK.ring_normals(mol, CK.hydrogen_classes(mol))
        cells = []
        for k, position in enumerate(mol.wavenumbers):
            if 380 < position < 1060:
                mode = mol.vectors[:, :, k]
                share = sum(float(mode[i] @ normal) ** 2 for i, normal in normals.items())
                cells.append(f"{position:.0f}:{share:.2f}")
        print(name, " ".join(cells))


if __name__ == "__main__":
    main()
