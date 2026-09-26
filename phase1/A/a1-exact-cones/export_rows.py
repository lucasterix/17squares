"""Export exact row data (value at E1, gradient, side flag, Hessian) for every row of charts A and B
-> rows_exact.json (for A2/A3/A4).  Variables are named '<square>:<x|y|t>' (t = signed rotation phi_i)."""
import json, hashlib
from kfield import *
from chart import *
from hessian_distinct import row_hess

specs = set()
for name in ("A", "B"):
    for sel, rows in selections(chart_def(name)):
        specs.update(rows)
out = {"description": __doc__, "rows": {}}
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
blob = json.dumps(out, indent=0).encode()
open("rows_exact.json", "wb").write(blob)
print("rows_exact.json:", len(out["rows"]), "rows; sha256", hashlib.sha256(blob).hexdigest())
