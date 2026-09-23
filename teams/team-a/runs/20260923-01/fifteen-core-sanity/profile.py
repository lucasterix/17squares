"""Violation / tightness profile of the best float record(s) (discovery).
Usage: python3 profile.py file.jsonl [...]  -> prints best record's near-tight atoms."""
import json, math, sys
import sq
R = []
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l)
        if "x" in r and r["E_feas"] < 1e-20:
            R.append(r)
R.sort(key=lambda r: r["L_feas"])
b = R[0]
x, L = b["x"], b["L_feas"]
sq.FORCED = {}
nc = 15
th = sq.angles(x, nc)
print("best:", b["tag"], "L_feas=%.9f" % L, "free tilts(deg):", b["free_tilt_deg"])
print("core tilts at bound 1/64:", sum(1 for k in range(nc) if abs(abs(th[k]) - sq.TMAX) < 1e-6))
prof = sq.tight_profile(x, L, nc, tol=1e-5)
walls = [p for p in prof if p[0] == "wall"]
pairs = [p for p in prof if p[0] == "pair"]
print("tight walls (slack<1e-5):", len(walls), "tight pairs (gap<1e-5):", len(pairs))
print("pairs involving free squares:", [(p[1], p[2], "%.1e" % p[3]) for p in pairs if p[1] >= 15 or p[2] >= 15])
