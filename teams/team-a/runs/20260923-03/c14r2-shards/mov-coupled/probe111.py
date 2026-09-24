"""probe111.py -- DISCOVERY (floats inside mwitness.run; exact check after): try to find an
exact DECOUPLED pair witness for mpairs_111_0e000e01-0e110e00_mp at centres of its open boxes
(verified-open leaves in certs/mpairs_summary.json).  Writes witness/w111_pair_0e000e01-0e110e00_mp_decoupled.json
on success.  Not a packing; a witness only shows this decoupled pair job cannot be completed."""
import json, os, sys, time
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mwitness import run
S = {r["job"]: r for r in json.load(open(os.path.join(HERE, "certs", "mpairs_summary.json")))}
op = S["mpairs_111_0e000e01-0e110e00_mp"]["open"]
step = max(1, len(op) // int(sys.argv[1] if len(sys.argv) > 1 else 12))
for k in range(0, len(op), step):
    b = op[k]
    ms = [(Q(b[0][0]) + Q(b[0][1])) / 2, (Q(b[1][0]) + Q(b[1][1])) / 2]
    t0 = time.time()
    res = run(111, ["0e000e01", "0e110e00"], [-1, 1], ms, False, nodes=20000)
    print(k, [float(m) for m in ms], res["bnb_status"], res.get("EXACT_WITNESS"), res.get("min_option_slack"), round(time.time() - t0, 1), flush=True)
    if res.get("EXACT_WITNESS"):
        json.dump(res, open(os.path.join(HERE, "witness", "w111_pair_0e000e01-0e110e00_mp_decoupled.json"), "w"), indent=0)
        break
