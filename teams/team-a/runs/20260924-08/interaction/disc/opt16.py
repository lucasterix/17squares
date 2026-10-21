"""opt16.py -- FLOAT discovery (never evidence): penalty minimisation for a C14 constant-hole structure with
14 near-axis A squares (unit, angle variable in [-EPS,EPS], cores obey Fix p in [ks,ks+d], q in [ls,ls+d])
and N T squares with prescribed cells (typing rows B1-B3 of C14X for the given x/y label boxes).
Optional: free disk of radius 1/2 (third square) as an extra object."""
import math, random, sys, json
from geo import *

def square_pen_grad(xa, ya, ta, xb, yb, tb):
    P = verts(xa, ya, ta); Q = verts(xb, yb, tb)
    best = None
    for n in normals(ta) + normals(tb):
        a0, a1 = proj(P, n); b0, b1 = proj(Q, n)
        ov = min(a1, b1) - max(a0, b0)
        if best is None or ov < best[0]:
            # direction: if a is 'left' of b along n (centre proj smaller), moving a by -n reduces overlap
            ca = xa*n[0] + ya*n[1]; cb = xb*n[0] + yb*n[1]
            sgn = 1.0 if ca <= cb else -1.0
            best = (ov, n, sgn)
    return best

class Problem:
    def __init__(self, holes, tcells, disk=False, atilt=True):
        self.holes = set(holes)
        self.cells = [(k, l) for k in range(4) for l in range(4) if (k, l) not in self.holes]
        self.tcells = tcells  # list of dicts with xlo/xhi constraints on x-f/2 and x+f/2 etc
        self.disk = disk
        self.atilt = atilt
    def unpack(self, v):
        A = []
        i = 0
        for (k, l) in self.cells:
            A.append((v[i], v[i+1], v[i+2] if self.atilt else 0.0)); i += 3
        T = []
        for _ in self.tcells:
            T.append((v[i], v[i+1], v[i+2])); i += 3
        D = (v[i], v[i+1]) if self.disk else None
        return A, T, D
    def nvar(self):
        return 3*len(self.cells) + 3*len(self.tcells) + (2 if self.disk else 0)
    def project(self, v):
        i = 0
        for (k, l) in self.cells:
            v[i] = min(max(v[i], k*s + s/2), k*s + d + s/2)
            v[i+1] = min(max(v[i+1], l*s + s/2), l*s + d + s/2)
            v[i+2] = min(max(v[i+2], -EPS), EPS) if self.atilt else 0.0
            i += 3
        for tc in self.tcells:
            th = v[i+2]
            lo, hi = tc.get('thlo', 1/64 + 1e-4), tc.get('thhi', math.pi/4)
            sg = tc['sign']
            a = abs(th)
            a = min(max(a, lo), hi)
            v[i+2] = sg*a
            i += 3
        return v
    def energy(self, v, grad=True, detail=False):
        A, T, D = self.unpack(v)
        objs = [(a[0], a[1], a[2]) for a in A] + [(t[0], t[1], t[2]) for t in T]
        nA = len(A)
        g = [0.0]*len(v)
        E = 0.0
        rep = []
        def gidx(o):
            return 3*o if o < nA else 3*nA + 3*(o-nA)
        for i in range(len(objs)):
            xi, yi, ti = objs[i]
            for j in range(i+1, len(objs)):
                xj, yj, tj = objs[j]
                if (xi-xj)**2 + (yi-yj)**2 > 2.0: continue
                ov, n, sg = square_pen_grad(xi, yi, ti, xj, yj, tj)
                if ov > 0:
                    E += ov*ov
                    if detail: rep.append(('pair', i, j, ov))
                    if grad:
                        gi, gj = gidx(i), gidx(j)
                        # d ov / d ci = sg * n  (moving i towards +n increases overlap if i is left)
                        g[gi] += 2*ov*sg*n[0]; g[gi+1] += 2*ov*sg*n[1]
                        g[gj] -= 2*ov*sg*n[0]; g[gj+1] -= 2*ov*sg*n[1]
        # container
        for o, (x, y, t) in enumerate(objs):
            hw = (abs(math.cos(t)) + abs(math.sin(t)))/2
            gi = gidx(o)
            for val, dx, dy in ((hw - x, -1, 0), (x + hw - V, 1, 0), (hw - y, 0, -1), (y + hw - V, 0, 1)):
                if val > 0:
                    E += val*val
                    if detail: rep.append(('wall', o, val))
                    g[gi] += 2*val*dx; g[gi+1] += 2*val*dy
        # typing for T squares
        for k, (x, y, t) in enumerate(T):
            tc = self.tcells[k]
            f = f_of(tilt(t))
            gi = 3*nA + 3*k
            for (lo, hi, idx, sgnf) in tc['rows']:
                # constraint: lo <= coord + sgnf*f/2 <= hi
                coord = x if idx == 0 else y
                val = coord + sgnf*f/2
                if lo is not None and val < lo:
                    E += (lo - val)**2; g[gi+idx] -= 2*(lo-val)
                    if detail: rep.append(('type', k, 'lo', lo - val))
                if hi is not None and val > hi:
                    E += (val - hi)**2; g[gi+idx] += 2*(val-hi)
                    if detail: rep.append(('type', k, 'hi', val - hi))
        # disk
        if D is not None:
            px, py = D
            gi = len(v) - 2
            for val, dx, dy in ((0.5 - px, -1, 0), (px - V + 0.5, 1, 0), (0.5 - py, 0, -1), (py - V + 0.5, 0, 1)):
                if val > 0:
                    E += val*val; g[gi] += 2*val*dx; g[gi+1] += 2*val*dy
            for o, (x, y, t) in enumerate(objs):
                if (x-px)**2 + (y-py)**2 > 1.5: continue
                # distance from p to square o (signed penetration of disk radius 1/2)
                c, sn = math.cos(t), math.sin(t)
                u = (px-x)*c + (py-y)*sn; w_ = -(px-x)*sn + (py-y)*c
                qu = max(abs(u) - 0.5, 0); qw = max(abs(w_) - 0.5, 0)
                dist = math.hypot(qu, qw)
                if qu == 0 and qw == 0:
                    dist = -min(0.5-abs(u), 0.5-abs(w_))
                ov = 0.5 - dist
                if ov > 0:
                    E += ov*ov
                    if detail: rep.append(('disk', o, ov))
                    # numeric grad wrt p
                    eps = 1e-7
                    for kk, (ddx, ddy) in enumerate(((eps, 0), (0, eps))):
                        u2 = (px+ddx-x)*c + (py+ddy-y)*sn; w2 = -(px+ddx-x)*sn + (py+ddy-y)*c
                        qu2 = max(abs(u2)-0.5, 0); qw2 = max(abs(w2)-0.5, 0)
                        d2 = math.hypot(qu2, qw2)
                        if qu2 == 0 and qw2 == 0: d2 = -min(0.5-abs(u2), 0.5-abs(w2))
                        dd = (d2 - dist)/eps
                        g[gi+kk] += -2*ov*dd
                        g[gidx(o)+kk] += 2*ov*dd
        if detail: return E, rep
        return E, g

def angle_grads(prob, v, E0):
    # finite differences for angle variables
    g = {}
    idxs = []
    nA = len(prob.cells)
    if prob.atilt:
        idxs += [3*i+2 for i in range(nA)]
    idxs += [3*nA + 3*k + 2 for k in range(len(prob.tcells))]
    for i in idxs:
        h = 1e-6
        v2 = list(v); v2[i] += h
        E1, _ = prob.energy(v2, grad=False) if False else prob.energy(v2)
        g[i] = (E1 - E0)/h
    return g

def minimise(prob, v, iters=3000, lr=0.05, verbose=False):
    v = prob.project(list(v))
    E, g = prob.energy(v)
    for it in range(iters):
        ag = angle_grads(prob, v, E)
        for i, gg in ag.items(): g[i] = gg
        gn = math.sqrt(sum(x*x for x in g)) + 1e-30
        step = lr
        while True:
            v2 = prob.project([v[i] - step*g[i]/gn*min(1.0, gn) for i in range(len(v))])
            E2, g2 = prob.energy(v2)
            if E2 < E or step < 1e-12:
                break
            step *= 0.5
        if E2 >= E:
            break
        v, E, g = v2, E2, g2
        lr = min(step*1.5, 0.2)
        if verbose and it % 200 == 0:
            print(it, E, flush=True)
        if E < 1e-18: break
    return v, E
