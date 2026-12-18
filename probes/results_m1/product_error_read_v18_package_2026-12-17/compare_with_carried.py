"""The rewritten carried product-error record against the one it replaced: only the run and the package check may differ (TASKS 380).

    python compare_with_carried.py <carried_before.json> <the rewritten record>
"""
import json
import sys
from pathlib import Path

before = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
after = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
# data_root: written plan-relative since 1c954a0f (TASKS 421), absolute before; the same folder.
ALLOWED = {"run", "checks", "provenance", "written", "data_root"}
differ = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
checks_differ = sorted(k for k in set(before["checks"]) | set(after["checks"]) if before["checks"].get(k) != after["checks"].get(k))
print("top-level keys that differ:", differ)
print("checks that differ:", checks_differ)
package = after["checks"].get("agrees_with_package", {})
print("agrees_with_package: largest difference", package.get("largest_difference_cm"), "tolerance", package.get("tolerance_cm"),
      "source", package.get("source"))
unexpected = [k for k in differ if k not in ALLOWED] + [k for k in checks_differ if k != "agrees_with_package"]
print("UNEXPECTED: " + ", ".join(unexpected) if unexpected else "only the run, provenance and the package check differ")
sys.exit(1 if unexpected or "agrees_with_package" not in after["checks"] else 0)
