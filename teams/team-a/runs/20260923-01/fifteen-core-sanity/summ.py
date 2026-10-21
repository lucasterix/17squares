"""Summarise JSONL search outputs (discovery). Usage: python3 summ.py file... [-n K]"""
import json, sys
n = 12
fs = [a for a in sys.argv[1:] if not a.startswith("-n")]
if any(a.startswith("-n") for a in sys.argv[1:]):
    n = int([a for a in sys.argv[1:] if a.startswith("-n")][0][2:])
R = []
for f in fs:
    for l in open(f):
        r = json.loads(l)
        if "x" in r:
            R.append(r)
        else:
            print("ERR", r)
ok = [r for r in R if r["E_feas"] < 1e-20]
print("records", len(R), "feasible(E_feas<1e-20)", len(ok))
ok.sort(key=lambda r: r["L_feas"])
for r in ok[:n]:
    print("%-45s L_feas=%.7f E_pen=%.1e free=%s" % (r["tag"][:45], r["L_feas"], r["E_pen"], r["free_tilt_deg"]))
