"""a3 FLOAT validation of the own Hessian enclosures (hessbound.mjs): finite-difference Hessians of all 63 chart-B'
rows at random points (incl. box corners) of B(r) must lie inside the exported signed enclosures; entries absent from
the enclosure list must be ~0. Also reports tightness (sampled max vs enclosure hi). Own code."""
import json, math, sys
import numpy as np
E1 = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'))
from mpmath import mp, mpf, cos, sin
mp.dps = 30
SQ = {s['i']: (mpf(s['float'][0]), mpf(s['float'][1]), mp.atan2(mpf(s['float'][3]), mpf(s['float'][2]))) for s in E1['squares']}
U = mpf(E1['U_float'].split()[0].strip('['))
EPS = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
N0 = [(1, 0), (0, 1), (-1, 0), (0, -1)]
rs = sys.argv[1]; r = float(eval(rs)); B = json.load(open('out/hess_own_%s.json' % rs.replace('/', '_')))

def pose(i, z):
    x0, y0, t0 = SQ[i]; return x0 + z.get('x%d' % i, 0), y0 + z.get('y%d' % i, 0), t0 + z.get('t%d' % i, 0)

def vert(i, k, z):
    x, y, t = pose(i, z); e1, e2 = EPS[k]; c, s = cos(t), sin(t)
    return x + (e1 * c - e2 * s) / 2, y + (e1 * s + e2 * c) / 2

def row(rid, z):
    p = rid.split(':')
    if p[0] == 'wall':
        i, k, w = int(p[1]), int(p[2]), p[3]; P = vert(i, k, z); v = P[0] if w[0] == 'x' else P[1]
        return v if w.endswith('>=0') else U - v
    if p[0] == 'shelfmid':
        x, y, t = pose(6, z); return y - cos(t) / 2 - 1
    o, m, q, k = map(int, p[1:5]); cst = mpf(3) / 2 if p[0] == 'strut' else mpf(1) / 2
    xo, yo, to = pose(o, z); c, s = cos(to), sin(to); nx, ny = N0[m][0] * c - N0[m][1] * s, N0[m][0] * s + N0[m][1] * c
    P = vert(q, k, z); return nx * (P[0] - xo) + ny * (P[1] - yo) - cst

def rvars(rid):
    p = rid.split(':')
    if p[0] == 'wall': sq = [int(p[1])]
    elif p[0] == 'shelfmid': sq = [6]
    else: sq = [int(p[1]), int(p[3])]
    return [v + str(i) for i in sq for v in 'xyt']

rng = np.random.default_rng(5); h = mpf('1e-6'); tol = 1e-7
worst_out = 0.0; nsamp = 0; tight = {}; bad = []
for rid, ents in B.items():
    vs = rvars(rid); E = {(e['a'], e['b']): e for e in ents}
    for smp in range(60):
        z = {}
        for v in vs:
            u = rng.random(); z[v] = mpf(r if u < 0.25 else (-r if u < 0.5 else rng.uniform(-r, r)))
        nsamp += 1
        for ia, a in enumerate(vs):
            for b in vs[ia:]:
                if a == b:
                    zp = dict(z); zp[a] += h; zm = dict(z); zm[a] -= h
                    H = (row(rid, zp) - 2 * row(rid, z) + row(rid, zm)) / h ** 2
                else:
                    def g(da, db):
                        zz = dict(z); zz[a] += da; zz[b] += db; return row(rid, zz)
                    H = (g(h, h) - g(h, -h) - g(-h, h) + g(-h, -h)) / (4 * h * h)
                H = float(H)
                key = (a, b) if (a, b) in E else ((b, a) if (b, a) in E else None)
                if key is None:
                    if abs(H) > tol: bad.append((rid, a, b, H, 'absent'))
                    continue
                e = E[key]
                out = max(e['lo'] - H, H - e['hi'], 0.0)
                worst_out = max(worst_out, out)
                if out > tol: bad.append((rid, a, b, H, e['lo'], e['hi']))
                t = tight.setdefault((rid,) + key, [e['hi'], -1e9, e['lo'], 1e9]); t[1] = max(t[1], H); t[3] = min(t[3], H)
gap_hi = max(t[0] - t[1] for t in tight.values()); gap_lo = max(t[3] - t[2] for t in tight.values())
print(json.dumps(dict(r=rs, rows=len(B), samples=nsamp, violations=len(bad), worst_excess=worst_out, examples=bad[:5],
                      max_gap_hi_minus_sampled_max=gap_hi, max_gap_sampled_min_minus_lo=gap_lo)))
