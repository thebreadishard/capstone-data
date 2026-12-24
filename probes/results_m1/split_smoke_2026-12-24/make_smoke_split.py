"""TASKS 455: the smoke's split folder — the frozen split of 20 Dec cut down to the molecules whose labels are in the corpus today
(the rest still computes in Helsinki). Same file names, so every tool reads it as it reads the real one; its checksums differ from
the real split's, so nothing trained or read on it can pass for the real thing.

    python make_smoke_split.py <split folder> <corpus molecules folder> <smoke split folder> [--write]
"""
import os
import sys
from pathlib import Path

LABELS = ("geometry.json", "hessian_b3lyp_analytic.npz", "hessian_wb97x_analytic.npz")


def has_labels(folder: Path) -> bool:
    return all((folder / name).is_file() for name in LABELS)


def main() -> int:
    split, corpus, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    write = "--write" in sys.argv[4:]
    present = {p.name for p in corpus.iterdir() if p.is_dir() and has_labels(p)}
    texts: dict[str, str] = {}
    for path in sorted(split.glob("split_*.txt")):
        ids = path.read_text(encoding="utf-8").split()
        kept = [i for i in ids if i in present]
        print(f"{path.name}: {len(kept)} of {len(ids)}")
        if not kept:
            raise SystemExit(f"{path.name}: no molecule of it has labels yet")
        texts[path.name] = "\n".join(kept) + "\n"
    for path in sorted(split.glob("split_*.tsv")):
        lines = path.read_text(encoding="utf-8").splitlines()
        kept_lines = [lines[0]] + [line for line in lines[1:] if line.split("\t")[0] in present]
        print(f"{path.name}: {len(kept_lines) - 1} of {len(lines) - 1} rows")
        texts[path.name] = "\n".join(kept_lines) + "\n"
    if not write:
        print("nothing written (pass --write)")
        return 0
    if out.exists():
        raise SystemExit(f"{out} exists: a smoke split is written once")
    out.mkdir(parents=True)
    for name, text in texts.items():
        tmp = out / (name + ".tmp")
        tmp.write_text(text, encoding="utf-8", newline="\n")
        os.replace(tmp, out / name)
    print(f"written {len(texts)} files to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
