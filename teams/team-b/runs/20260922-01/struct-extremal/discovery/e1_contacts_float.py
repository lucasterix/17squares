"""DISCOVERY ONLY (floating point via decimal, 50 digits). Not a certificate.
Lists E1 contacts: pair SAT gaps and wall gaps."""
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
    sq.append((P, [u, v]))
def dot(a, b): return a[0]*b[0] + a[1]*b[1]
def gap(i, j):
    P, A = sq[i]; Q, B = sq[j]
    best = None
    for n in A + B:
        p = [dot(t, n) for t in P]; q = [dot(t, n) for t in Q]
        g = max(min(q) - max(p), min(p) - max(q))
        best = g if best is None or g > best else best
    return best
tol = D('1e-40')
for i in range(17):
    P = sq[i][0]
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    walls = []
    if min(xs) < tol: walls.append('x=0')
    if L - max(xs) < tol: walls.append('x=L')
    if min(ys) < tol: walls.append('y=0')
    if L - max(ys) < tol: walls.append('y=L')
    nb = [j for j in range(17) if j != i and gap(i, j) < tol]
    print(i, 'walls', walls, 'contacts', nb)
print('near-contacts (gap < 1e-3):')
for i in range(17):
    for j in range(i+1, 17):
        g = gap(i, j)
        if tol <= g < D('1e-3'): print(i, j, float(g))
