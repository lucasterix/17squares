"""DISCOVERY ONLY (decimal, 60 digits; not a certificate).
For E1's tilted squares with exactly two contacts, list every separating edge normal
achieving gap ~0 (|gap| < 1e-40), oriented towards the tilted square, and test antipodality."""
import json, os
from decimal import Decimal as D, getcontext
getcontext().prec = 60
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *['..']*6))
d = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
L = D(d['L'])
sq = []
for s in d['squares']:
    x, y, c, si = D(s['x']), D(s['y']), D(s['cos']), D(s['sin'])
    u = (c, si); v = (-si, c)
    P = [(x + a*u[0]/2 + b*v[0]/2, y + a*u[1]/2 + b*v[1]/2) for a, b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    sq.append((P, [u, v, (-c, -si), (si, -c)]))
def dot(a, b): return a[0]*b[0] + a[1]*b[1]
tol = D('1e-40')
for i in (4, 13):
    P, Ai = sq[i]
    for j in range(17):
        if j == i: continue
        Q, Aj = sq[j]
        for n in Ai + Aj:
            # line with normal n separating Q (below) from P (above): min n.P - max n.Q
            g = min(dot(t, n) for t in P) - max(dot(t, n) for t in Q)
            if abs(g) < tol:
                print('square', i, 'contact with', j, 'normal towards', i, ':', [float(n[0]), float(n[1])])
