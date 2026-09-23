"""open_view.py (NEW): histogram (degrees, rounded) of the open boxes of a job in a summary file."""
import json, math, sys, collections
from fractions import Fraction as F
lvl, job = sys.argv[1], sys.argv[2]
s = {r["job"]: r for r in json.load(open(f"certs/{lvl}_summary.json"))}[job]
d = lambda x: 2 * math.degrees(math.atan(float(F(x))))
c = collections.Counter()
for b in s["open"]:
    fl = b[-1] if isinstance(b[-1], str) else "-"
    bx = [x for x in b if not isinstance(x, str)]
    c[(fl,) + tuple(f"{d(x[0]):.1f}-{d(x[1]):.1f}" if len(sys.argv) > 3 else round(d(x[0])) for x in bx)] += 1
for k, v in sorted(c.items()):
    print(k, v)
print("boxes", s["boxes"], "open", len(s["open"]), "secs", s["secs"])
