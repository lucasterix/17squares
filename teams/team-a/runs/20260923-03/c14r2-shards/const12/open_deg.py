"""open_deg.py (run 04, NEW; INFORMATION ONLY): bounding ranges (degrees) and widths of the open boxes of a job."""
import json, math, sys
from fractions import Fraction as F
lvl = sys.argv[1].split("_")[0]
d = {r["job"]: r for r in json.load(open(f"certs/{lvl}_summary.json"))}
r = d[sys.argv[1]]
o = r["open"]
N = len(r["regions"])
deg = lambda m: math.degrees(2 * math.atan(float(F(m))))
fl = {}
for b in o:
    k = b[-1] if isinstance(b[-1], str) else "-"
    fl[k] = fl.get(k, 0) + 1
print(sys.argv[1], "open", len(o), fl, "depth", r["depth"])
for i in range(N):
    lo = min(deg(b[i][0]) for b in o); hi = max(deg(b[i][1]) for b in o)
    ws = sorted(float(F(b[i][1]) - F(b[i][0])) for b in o)
    print(f"  dim {i}: {lo:.3f}..{hi:.3f} deg, width min {ws[0]:.2e} max {ws[-1]:.2e}")
# coarse histogram on a 1-degree grid
from collections import Counter
c = Counter(tuple(int(deg((F(b[i][0]) + F(b[i][1])) / 2)) for i in range(N)) for b in o)
print("  1-deg cells:", sorted(c.items())[:40])
