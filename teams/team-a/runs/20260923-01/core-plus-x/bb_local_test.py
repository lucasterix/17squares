import sys, math, json, time
from fractions import Fraction as Fr
from bb_pair import certify
def tbox(theta_deg, x, y, dt, dxy):
    a = theta_deg % 90.0
    t = math.tan(math.radians(a) / 2)
    F = lambda v: Fr(v).limit_denominator(10**6)
    return (F(max(0, t - dt)), F(min(0.999999, t + dt)), F(x - dxy), F(x + dxy), F(y - dxy), F(y + dxy))
res = json.loads(open(sys.argv[1]).read().split("BEST ")[1].split("\n")[0]) if sys.argv[1].endswith(".log") else None
q1, q2 = res["Q1"], res["Q2"]
r = int(sys.argv[2]); dt = float(sys.argv[3]); dxy = float(sys.argv[4]); jb = sys.argv[5] == "jb"
b1 = tbox(*q1, dt, dxy); b2 = tbox(*q2, dt, dxy)
out = certify(b1, b2, r, jb=jb, max_nodes=int(sys.argv[6]), log=sys.stdout)
print("nodes", out["nodes"], "stats", out["stats"], "unresolved", len(out["unresolved"]), "t=%.1f" % out["time"])
