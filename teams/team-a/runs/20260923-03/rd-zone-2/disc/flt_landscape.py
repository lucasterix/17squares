"""HEURISTIC: deficit landscape delta(c) = 1 - min_{|t|<=T} I_W(c,t) over a zone cell."""
import sys, json, math
from flt_lib import *
from fractions import Fraction as Fr
def load_w(fn):
    J = json.load(open(fn)); m = J['m']
    keys, idx = orbits(m)
    kv = {tuple(k): float(Fr(v)) for k, v in zip(J['keys'], J['orbit_values'])} if 'orbit_values' in J else {tuple(k): v for k, v in zip(J['keys'], J['x'])}
    X = [[kv[keys[idx[(a, b)]]] for b in range(m)] for a in range(m)]
    tot = sum(sum(r) for r in X); X = [[v * m * m / tot for v in r] for r in X]
    return m, X
if __name__ == '__main__':
    fn = sys.argv[1]; T = float(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 9
    m, X = load_w(fn); g = Grid(m=m)
    a, b = zone(g, T); gc = g.d / 2 + g.s   # gap centre of zone cell (1,1)
    half = (b - a) / 2
    tl = [T * k / 8 for k in range(-8, 9)]
    print(f"T={T} zone cell half-width {half:.4f}, gap centre {gc:.4f}")
    rows = []
    for j in range(n - 1, -1, -1):
        v = -half + 2 * half * (j + 0.5) / n
        row = []
        for i in range(n):
            u = -half + 2 * half * (i + 0.5) / n
            vals = [(IW(g, X, t, gc + u, gc + v), t) for t in tl]
            mn = min(vals)
            row.append((1 - mn[0], mn[1]))
        rows.append(row)
        print(' '.join(f"{d:6.3f}{'+' if t > 0 else ('-' if t < 0 else '0')}" for d, t in row))
