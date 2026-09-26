"""Burns packing: structure, contacts, chain identification (FLOAT, from burns_F2_exact.json, 1e-15-level data)."""
import json, numpy as np
from fractions import Fraction as F
d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1/burns_F2_exact.json'))
L = float(F(d['L']))
S = []
for q in d['squares']:
    x, y, c, s = (float(F(q[k])) for k in ('x', 'y', 'cos', 'sin'))
    S.append((x, y, np.arctan2(s, c)))
def verts(x, y, a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[x + (e1*c - e2*s)/2, y + (e1*s + e2*c)/2] for e1, e2 in [(1,1),(-1,1),(-1,-1),(1,-1)]])
V = [verts(*q) for q in S]
print("L =", L)
for i, (x, y, a) in enumerate(S):
    print(i, "%.6f %.6f %8.4f deg  (mod 90: %.4f)" % (x, y, np.degrees(a), np.degrees(a) % 90))
def gap(i, j):
    best = -np.inf; info = None
    for (o, q) in [(i, j), (j, i)]:
        for m in range(4):
            a = S[o][2] + m*np.pi/2; n = np.array([np.cos(a), np.sin(a)]); t = np.array([-np.sin(a), np.cos(a)])
            g = (V[q] - S[o][:2]) @ n - .5
            if g.min() > best:
                best = g.min(); k = int(np.argmin(g)); info = (o, m, q, [kk for kk in range(4) if abs(g[kk] - g.min()) < 1e-7], float((V[q][k] - S[o][:2]) @ t))
    return best, info
print("contacts (gap < 1e-7):")
for i in range(17):
    for j in range(i+1, 17):
        g, info = gap(i, j)
        if g < 1e-7:
            print("  (%d,%d) gap %.1e  owner %d edge %d <- sq %d verts %s tang %.4f" % (i, j, g, *info))
print("walls:")
for i in range(17):
    w = []
    for nm, val in [('x=0', V[i][:, 0].min()), ('y=0', V[i][:, 1].min()), ('x=L', L - V[i][:, 0].max()), ('y=L', L - V[i][:, 1].max())]:
        if abs(val) < 1e-7: w.append(nm)
    if w: print("  ", i, w)
