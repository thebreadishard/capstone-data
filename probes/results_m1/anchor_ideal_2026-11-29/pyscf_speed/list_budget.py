"""How much of the ideal list fits a budget of core-hours, cheapest first within a class-balanced order and plainly cheapest first."""
import csv
import sys
from collections import Counter

rows = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"), delimiter="\t") if r["state"] != "have or making"]
for r in rows:
    r["h"] = float(r["core_hours"])
rows.sort(key=lambda r: r["h"])
print("to make:", len(rows), "core-hours:", round(sum(r["h"] for r in rows)))
for budget in (115_000, 154_000, 300_000, 500_000, 1_000_000):
    total, taken = 0.0, []
    for r in rows:
        if total + r["h"] > budget:
            break
        total += r["h"]
        taken.append(r)
    kinds = Counter(r["class"] for r in taken)
    print(f"\nbudget {budget:,}: {len(taken)} molecules, {total:,.0f} core-hours, largest {max(int(r['ccpvdz_functions']) for r in taken)} functions")
    print("  " + "; ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
sizes = Counter((int(r["ccpvdz_functions"]) - 1) // 50 * 50 + 50 for r in rows)
print("\nby size (up to):", sorted(sizes.items()))
print("median core-hours:", rows[len(rows) // 2]["h"], "cheapest:", rows[0]["h"], rows[0]["name"], "dearest:", rows[-1]["h"], rows[-1]["name"])
