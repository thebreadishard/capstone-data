"""TASKS 218 (a): per server batch the test molecules it computes, as an ids file for the measurement there.

Every molecule of the split's test sets that a batch's ids.txt names is listed for that batch, smallest first, in two
files: the judged sets' molecules and the size test's (their points take an hour and more, a run of its own). The runner on the server
measures a molecule's modes below the threshold and writes a report for one that has none, so nothing is selected by
frequency here: the labels are not on this machine yet.

Usage (from plans/05_delta-probed-ir-pipeline):
    python probes/results_m1/low_mode_test_labels_2026-12-25/server_test_ids.py <split tsv> <name>=<batch ids.txt> [...]
writes ids_<name>_judged.txt and ids_<name>_size.txt beside this script and prints the counts; a test molecule no batch names and without labels in the
corpus is counted.
"""
from __future__ import annotations

import csv
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parents[2] / "modules" / "05_support_predictor" / "corpus" / "molecules"
SIZE_TEST = "test_size"


def main() -> None:
    with Path(sys.argv[1]).open(encoding="utf-8", newline="") as handle:
        tests = {r["id"]: r for r in csv.DictReader(handle, delimiter="\t") if r["set"].startswith("test_")}
    named: set[str] = set()
    for pair in sys.argv[2:]:
        name, _, ids_file = pair.partition("=")
        ids = {line.split()[0] for line in Path(ids_file).read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")}
        named |= ids & set(tests)
        for part, of_size in (("judged", False), ("size", True)):
            mine = sorted((i for i in ids & set(tests) if (tests[i]["set"] == SIZE_TEST) == of_size), key=lambda i: (int(tests[i]["heavy"]), i))
            header = f"# TASKS 218 (a): the test molecules of batch {name}, {'the size test' if of_size else 'the judged sets'}: {len(mine)}"
            out = HERE / f"ids_{name}_{part}.txt"
            partial = out.with_name(out.name + ".partial")
            partial.write_text("\n".join([header, *mine]) + "\n", encoding="ascii", newline="\n")
            os.replace(partial, out)
            print(header[2:])
    in_corpus = {i for i in tests if (CORPUS / i / "hessian_wb97x_analytic.npz").is_file()}
    print(f"{len(tests)} test molecules: {len(in_corpus)} with labels in the corpus, {len(named - in_corpus)} in these batches, "
          f"{len(set(tests) - in_corpus - named)} in neither")


if __name__ == "__main__":
    main()
