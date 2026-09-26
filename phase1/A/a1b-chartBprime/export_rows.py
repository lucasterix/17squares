"""Export exact row data (value at E1, gradient, side flag, Hessian) for every row of chart B' (all 128 branches)
-> rows_exact_Bprime.json (for A2/A3/A5).  Variables are named '<square>:<x|y|t>' (t = signed rotation phi_i
relative to the E1 angle of the same labelled square).  Hessian keys 'a|b' with a <= b (sorted); the Hessian is
symmetric; each entry H_ab = d^2 g/(dz_a dz_b) is stored ONCE (a<=b), so the second-order Taylor term is
1/2 d^T H d = 1/2 sum_a H_aa d_a^2 + sum_{a<b} H_ab d_a d_b.
Adapted from a1-exact-cones/export_rows.py (A1)."""
import json, hashlib
from kfield import *
from chart import *
from hessian_distinct import row_hess

specs = set()
for sel, rows in selections(chart_def("Bp")):
    specs.update(rows)
out = {"description": __doc__, "chart": "Bp", "rows": {}}
for sp in sorted(specs, key=spec_str):
    g, dL = row_grad(sp)
    H = row_hess(sp)
    out["rows"][spec_str(sp)] = {
        "value_at_E1_is_zero": row_value(sp).is_zero(),
        "grad": {"%d:%s" % kk: v.to_json() for kk, v in sorted(g.items())},
        "dL": dL,
        "hess": {"%d:%s|%d:%s" % (a[0], a[1], b[0], b[1]): v.to_json() for (a, b), v in sorted(H.items())},
    }
assert all(r["value_at_E1_is_zero"] for r in out["rows"].values())
assert "shelfmid:6" in out["rows"] and not any(k.startswith("shelf:") for k in out["rows"])
blob = json.dumps(out, indent=0).encode()
open("rows_exact_Bprime.json", "wb").write(blob)
print("rows_exact_Bprime.json:", len(out["rows"]), "rows; sha256", hashlib.sha256(blob).hexdigest())
