"""Exact scope comparison only. Does not execute a geometric search."""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
prov = json.loads((HERE / "PROVENANCE.json").read_text())
for row in prov["files"]:
    assert hashlib.sha256((HERE / row["path"]).read_bytes()).hexdigest() == row["sha256"]
claims = {r["id"]: r for r in json.loads((HERE / "ACCEPTED_SCOPES.json").read_text())["claims"]}
assert all(r["status"] == "accepted-master-audited" for r in claims.values())
script = (HERE / "inputs/xaudit-interaction/run_xa_tp.sh").read_text()
vals = {name: F(value) for name, value in re.findall(r"\b([MABC])=(\d+/\d+)", script)}
assert vals == {"M": F(497689, 1280000), "A": F(8490713, 25600000),
                "B": F(1828193, 5120000), "C": F(2163319, 6400000)}
cases = []
for inst, a, b, g, h in re.findall(r"xa_tp\.py (\w+) \$([MABC]) \$([MABC]) (-?1) (-?1)", script):
    cases.append((inst, vals[a], vals[b], int(g), int(h)))
# The mm call is separate in the original audit report, not in its eleven-job launcher.
cases.append(("si12_0102", vals["M"], vals["M"], -1, -1))
assert len(cases) == len(set(cases)) == 12
lo, hi = F(492689, 1280000), F(497689, 1280000)
assert lo < vals["M"] == hi and hi - lo == F(1, 256)
assert "[492689/1280000,497689/1280000]" in claims["ATCBOX77"]["statement"]
assert "two minus-sign exceptional squares both typed in cell 0102" in claims["ATCBOX77"]["statement"]
rows = []
for inst, a, b, g, h in sorted(cases):
    if inst.startswith("si20_"):
        assert inst in {"si20_0101", "si20_0202"}
        assert ((a, b) == (vals["A"], vals["B"]) and g == h) or (
            a == b == vals["C"] and g == -h)
        status, reason = "inherited_actual_packing_corollary", "C14-SI20-FULL"
    elif (g, h) == (-1, -1):
        assert inst == "si12_0102" and a == b == hi
        status, reason = "inherited_actual_packing_corollary", "ATCBOX77 closed corner"
    else:
        assert inst == "si12_0102" and a == b == vals["M"]
        status, reason = "candidate_not_admitted", "No listed admitted theorem established for this sign case"
    rows.append({"instance": inst, "m": [str(a), str(b)], "signs": [g, h],
                 "status": status, "reason": reason})
assert sum(r["status"] == "inherited_actual_packing_corollary" for r in rows) == 9
assert sum(r["status"] == "candidate_not_admitted" for r in rows) == 3
result = {"ok": True, "source_files_bound": len(prov["files"]), "cases": rows,
          "inherited_actual_packing_corollaries": 9, "unadmitted_labelled_points": 3,
          "unadmitted_sign_classes_up_to_label_exchange": 2,
          "full_t_only_model_emptiness_admitted": False, "geometric_search_executed": False,
          "new_packing_exclusion": False,
          "note": "SI20 packing exclusion does not imply emptiness of its weaker T-only relaxation. Equal-tilt label exchange identifies pm/mp; no spatial sign-reversal symmetry is used."}
(HERE / "SCOPE_CHECK.json").write_text(json.dumps(result, indent=2) + "\n")
print("SCOPE PASS: 9 inherited packing corollaries; 3 labelled point candidates; no geometry executed.")
