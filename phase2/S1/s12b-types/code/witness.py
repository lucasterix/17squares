"""p2-s12b-types: genuine-separation witnesses for negative controls of the SAT checkers.
For a line (o, m, q) and radius r: maximise min_k g_{o,m,q,k} over poses of o and q within r of E1 (float, scipy,
many starts), round the offsets to rationals inside the box, and certify with mpmath.iv (vertex form, same loader as
satB.py) that min_k g_k >= 0 at that exact pose, i.e. the line genuinely separates the PAIR there (no other squares).
Usage: witness.py <r> <o:m:q> [<o:m:q> ...]   -> data/witness_<r>.json ; exit 0 iff every witness is certified."""
import sys, os, json, itertools
from fractions import Fraction
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv_saved = list(sys.argv)
import satB as B          # loader, gvals (mpmath.iv); satB's __main__ is not executed on import
from mpmath import iv

r = Fraction(sys.argv[1]); rf = float(r)
lines = [tuple(int(v) for v in s.split(":")) for s in sys.argv[2:]]
F0 = {i: tuple(float(v.mid) for v in B.POSE[i]) for i in B.POSE}


def gfloat(o, m, q, z):
    xo, yo, co, so = F0[o]; xq, yq, cq, sq = F0[q]
    xo += z[0]; yo += z[1]; xq += z[3]; yq += z[4]
    c1, s1 = np.cos(z[2]), np.sin(z[2]); c2, s2 = np.cos(z[5]), np.sin(z[5])
    co, so = co * c1 - so * s1, so * c1 + co * s1
    cq, sq = cq * c2 - sq * s2, sq * c2 + cq * s2
    n = [(co, so), (-so, co), (-co, -so), (so, -co)][m]
    return min(n[0] * (xq + (e1 * cq - e2 * sq) / 2 - xo) + n[1] * (yq + (e1 * sq + e2 * cq) / 2 - yo) - 0.5 for (e1, e2) in B.EPS)


out = []; allok = True
rng = np.random.default_rng(7)
for (o, m, q) in lines:
    best = None
    starts = [np.array(s) * rf for s in itertools.product((-1, 0, 1), repeat=6)][::7] + [rng.uniform(-rf, rf, 6) for _ in range(60)]
    for s in starts:
        res = minimize(lambda z: -gfloat(o, m, q, z), s, method="L-BFGS-B", bounds=[(-rf, rf)] * 6)
        if best is None or res.fun < best.fun:
            best = res
    z = [max(-r, min(r, Fraction(v).limit_denominator(10 ** 6))) for v in best.x]
    I = [iv.mpf([B.ivq(v).a, B.ivq(v).b]) for v in z]
    g = B.gvals(o, m, q, I[:3], I[3:])
    lo = min(v.a for v in g)
    ok = bool(lo >= 0)
    allok &= ok
    rec = dict(line=[o, m, q], r=str(r), offsets=[str(v) for v in z], float_max_minG=-best.fun, certified_min_g_lower=float(lo),
               separates=ok, note="pair only (other squares ignored); offsets = pose - E1 pose (x, y, phi) of o then q")
    out.append(rec)
    print("line %d:%d|%d r=%s: float max min_k g = %+.6f ; certified lower bound at rational point %+.6e -> %s" % (
        o, m, q, r, -best.fun, float(lo), "GENUINE SEPARATION" if ok else "not certified"), flush=True)
json.dump(out, open(os.path.join(HERE, "..", "data", "witness_r%s.json" % str(r).replace("/", "_")), "w"), indent=1)
sys.exit(0 if allok else 1)
