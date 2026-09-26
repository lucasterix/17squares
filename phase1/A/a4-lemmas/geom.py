"""Float geometry kernel: constraint values, gradients, Hessians for walls / pair lines / struts.
Configuration vector z = (x0,y0,th0, x1,y1,th1, ..., x16,y16,th16, L)  (len 52)."""
import numpy as np, json
import mpmath as mp
from e1 import SQ, L as LMP

N = 17; NV = 3*N + 1; IL = 3*N
Z0 = np.array([float(v) for sq in SQ for v in sq] + [float(LMP)])
U = float(LMP)
# vertex local offsets for k=0..3 : (e1,e2) in [(1,1),(-1,1),(-1,-1),(1,-1)] -> r = (e1 u + e2 v)/2
EK = [(1,1),(-1,1),(-1,-1),(1,-1)]

def vert(z, i, k):
    x, y, a = z[3*i], z[3*i+1], z[3*i+2]
    e1, e2 = EK[k]; c, s = np.cos(a), np.sin(a)
    return np.array([x + (e1*c - e2*s)/2, y + (e1*s + e2*c)/2])

def nrm(z, o, m):
    a = z[3*o+2] + m*np.pi/2
    return np.array([np.cos(a), np.sin(a)])

def J(v): return np.array([-v[1], v[0]])

def cval(z, con):
    """value of constraint (>=0 feasible)"""
    t = con[0]
    if t == 'wall':
        _, i, k, w = con; P = vert(z, i, k); L = z[IL]
        return {'x>=0': P[0], 'y>=0': P[1], 'x<=L': L-P[0], 'y<=L': L-P[1]}[w]
    if t in ('pair', 'strut'):
        _, o, m, q, k = con[:5]; off = 0.5 if t == 'pair' else 1.5
        n = nrm(z, o, m); P = vert(z, q, k); a = z[3*o:3*o+2]
        return n @ (P - a) - off
    raise ValueError(con)

def cgrad(z, con):
    g = np.zeros(NV); t = con[0]
    if t == 'wall':
        _, i, k, w = con; P = vert(z, i, k); r = P - z[3*i:3*i+2]; Jr = J(r)
        if w == 'x>=0': g[3*i] = 1; g[3*i+2] = Jr[0]
        elif w == 'y>=0': g[3*i+1] = 1; g[3*i+2] = Jr[1]
        elif w == 'x<=L': g[3*i] = -1; g[3*i+2] = -Jr[0]; g[IL] = 1
        else: g[3*i+1] = -1; g[3*i+2] = -Jr[1]; g[IL] = 1
        return g
    _, o, m, q, k = con[:5]
    n = nrm(z, o, m); P = vert(z, q, k); ao = z[3*o:3*o+2]; aq = z[3*q:3*q+2]
    g[3*q:3*q+2] += n; g[3*o:3*o+2] -= n
    g[3*q+2] += n @ J(P - aq)
    g[3*o+2] += J(n) @ (P - ao)
    return g

def chess(z, con):
    """exact Hessian (52x52) of the constraint"""
    H = np.zeros((NV, NV)); t = con[0]
    if t == 'wall':
        _, i, k, w = con; P = vert(z, i, k); r = P - z[3*i:3*i+2]
        # d2P/dth2 = -r
        v = {'x>=0': -r[0], 'y>=0': -r[1], 'x<=L': r[0], 'y<=L': r[1]}[w]
        H[3*i+2, 3*i+2] = v
        return H
    _, o, m, q, k = con[:5]
    n = nrm(z, o, m); Jn = J(n); P = vert(z, q, k); ao = z[3*o:3*o+2]; aq = z[3*q:3*q+2]
    r = P - aq; Jr = J(r)
    io, iq = 3*o+2, 3*q+2
    # g = n(th_o).(aq + R(th_q) r0 - ao) - off
    # d2/dth_o2 = -n.(P-ao) ; d2/dth_q2 = n.(-r) ; d2/dth_o dth_q = Jn.Jr
    # d2/dth_o d aq = Jn ; d2/dth_o d ao = -Jn
    H[io, io] += -(n @ (P - ao))
    H[iq, iq] += -(n @ r)
    H[io, iq] += Jn @ Jr; H[iq, io] += Jn @ Jr
    for c in range(2):
        H[io, 3*q+c] += Jn[c]; H[3*q+c, io] += Jn[c]
        H[io, 3*o+c] -= Jn[c]; H[3*o+c, io] -= Jn[c]
    return H

def load_contacts():
    d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4-lemmas/contacts.json'))
    walls = [('wall', i, k, w) for (i, k, w) in d['walls']]
    pairs = []
    for c in d['contacts']:
        brs = []
        for b in c['branches']:
            brs.append([('pair', b['owner'], b['edge'], b['other'], k) for k in b['zverts']])
        pairs.append((tuple(c['pair']), brs))
    return walls, pairs, d['gaps']

def sep_gap(z, i, j):
    """exact SAT gap for squares i,j (max over 8 edge-lines of min over 4 vertices)"""
    best = -1e9
    for (o, q) in ((i, j), (j, i)):
        Vq = np.array([vert(z, q, k) for k in range(4)])
        for m in range(4):
            n = nrm(z, o, m)
            g = np.min((Vq - z[3*o:3*o+2]) @ n) - 0.5
            best = max(best, g)
    return best

def wall_margin(z, i):
    L = z[IL]
    V = np.array([vert(z, i, k) for k in range(4)])
    return min(V[:, 0].min(), V[:, 1].min(), L - V[:, 0].max(), L - V[:, 1].max())

def max_violation(z, squares=range(N)):
    sq = list(squares); v = 0.0
    for a in range(len(sq)):
        v = max(v, -wall_margin(z, sq[a]))
        for b in range(a+1, len(sq)):
            v = max(v, -sep_gap(z, sq[a], sq[b]))
    return v
