"""chainlib.py -- layered-chain value of a square packing (b1-chain-lemma).

Conventions (see chain_lemma.tex, Section 1):
  * container C = [0,L]^2; square i = closed unit square with centre (x_i,y_i) and
    orientation phi_i (the SET only depends on phi_i mod pi/2; we never fold signs:
    phi_i is used as given, any real number is fine).
  * omega(a) = |cos a| + |sin a|  (width of a unit square at angle a+psi in direction psi).
  * direction u = (cos psi, sin psi) with 0 <= psi <= pi/2 (first quadrant);
    the second quadrant is handled by ONE global reflection x -> L-x, phi -> -phi.
  * relation i <_psi j  ("i is psi-below j")  <=>  gap_psi(i,j) >= 0 where
      gap_psi(i,j) = u.(z_j - z_i) - (omega(phi_i-psi) + omega(phi_j-psi))/2
    = min_{Q_j} u.x - max_{Q_i} u.x.
  * DP (Theorem 5.2 of chain_lemma.tex):
      a_i  <= x_i,          b_i  <= y_i          (x-/y-chains from the left wall / floor)
      a'_i <= L - x_i,      b'_i <= L - y_i      (from the right wall / ceiling)
      p_i  <= u.z_i,        p'_i <= L(c+s) - u.z_i
    with the bent rule p_i >= c a_i + s b_i  and  p'_i >= c a'_i + s b'_i.
    Every rule adds  min(0, gap)  (exact correction) and a relation is admitted only if
    gap >= -tol.  Then  L(c+s) >= max_i (p_i + p'_i)  (valid for ALL packings).
  chain(P) = max over psi in Psi and over the two diagonal classes of that bound / (c+s).
Works with float (numpy) or with mpmath mpf (pass mp=True)."""
import math
import numpy as np

def omega(a, lib=math):
    return abs(lib.cos(a)) + abs(lib.sin(a))

def reflect(P, L):
    """global reflection x -> L - x (angles phi -> -phi). ONE D4 element for all squares."""
    return [(L - x, y, -ph) for (x, y, ph) in P]

class ChainDP:
    def __init__(self, P, L, lib=math, tol=1e-9):
        self.P = P; self.L = L; self.lib = lib; self.tol = tol
        self.n = len(P)

    def _chainpot(self, key_dir, psi, init, reverse=False):
        """longest-path potentials in direction psi.
        init[i] = initial lower bound (from walls / bent rule).
        forward : pot[i] lower bound on u.z_i (measured from the low side)
        reverse : pot[i] lower bound on (h_C(u) - u.z_i) (measured from the high side)
        returns pot, pred (predecessor index or None), gapused"""
        lib = self.lib; P = self.P; n = self.n
        c, s = lib.cos(psi), lib.sin(psi)
        proj = [c*x + s*y for (x, y, ph) in P]
        w = [omega(ph - psi, lib) for (x, y, ph) in P]
        order = sorted(range(n), key=lambda i: proj[i], reverse=reverse)
        pot = list(init); pred = [None]*n; gused = [None]*n
        for k, i in enumerate(order):
            for j in order[:k]:
                # forward: need j below i : gap(j,i) = proj_i - proj_j - (w_j+w_i)/2
                g = (proj[i] - proj[j]) - (w[i] + w[j])/2 if not reverse else (proj[j] - proj[i]) - (w[i] + w[j])/2
                if g >= -self.tol:
                    cand = pot[j] + (w[i] + w[j])/2 + (g if g < 0 else 0)
                    if cand > pot[i]:
                        pot[i] = cand; pred[i] = j; gused[i] = g
        return pot, pred, gused, w

    def bound(self, psi):
        """returns (B, info) with B = lower bound for L from direction psi (0<=psi<=pi/2)."""
        lib = self.lib; P = self.P; n = self.n
        c, s = lib.cos(psi), lib.sin(psi)
        wax = [omega(ph, lib) for (x, y, ph) in P]           # widths in x and y directions
        half = [wv/2 for wv in wax]
        a, pa, ga, _ = self._chainpot('x', 0*psi, half)                     # x from left wall
        b, pb, gb, _ = self._chainpot('y', 0*psi + lib.pi/2, half)          # y from floor
        a2, pa2, ga2, _ = self._chainpot('x', 0*psi, half, reverse=True)    # L-x from right wall
        b2, pb2, gb2, _ = self._chainpot('y', 0*psi + lib.pi/2, half, reverse=True)
        wu = [omega(ph - psi, lib) for (x, y, ph) in P]
        init_lo = []; bent_lo = []
        for i in range(n):
            v_bent = c*a[i] + s*b[i]
            v_cont = wu[i]/2                     # container only (dominated, kept for clarity)
            init_lo.append(max(v_bent, v_cont)); bent_lo.append(v_bent >= v_cont)
        init_hi = []; bent_hi = []
        for i in range(n):
            v_bent = c*a2[i] + s*b2[i]
            v_cont = wu[i]/2
            init_hi.append(max(v_bent, v_cont)); bent_hi.append(v_bent >= v_cont)
        p, pp, gp, _ = self._chainpot('u', psi, init_lo)
        p2, pp2, gp2, _ = self._chainpot('u', psi, init_hi, reverse=True)
        tot = [p[i] + p2[i] for i in range(n)]
        # the square i itself is counted in both p_i (as max u) and p2_i (as L(c+s)-min u):
        # p_i <= u.z_i + ... careful: p is a bound on u.z_i (centre), p2 on L(c+s)-u.z_i
        ibest = max(range(n), key=lambda i: tot[i])
        B = tot[ibest] / (c + s)
        info = dict(psi=psi, ibest=ibest, a=a, b=b, a2=a2, b2=b2, p=p, p2=p2,
                    pred=dict(a=pa, b=pb, a2=pa2, b2=pb2, p=pp, p2=pp2),
                    gap=dict(a=ga, b=gb, a2=ga2, b2=gb2, p=gp, p2=gp2), wu=wu, wax=wax)
        return B, info

    def explain(self, info):
        """reconstruct the certificate (tree) behind the best bound: list of used inequalities"""
        used = []
        def walk(kind, i):
            pred = info['pred'][kind]; gap = info['gap'][kind]
            j = pred[i]
            if j is not None:
                d = {'a': 'x', 'b': 'y', 'a2': 'x', 'b2': 'y', 'p': 'u', 'p2': 'u'}[kind]
                if kind in ('a', 'b', 'p'):
                    used.append(('sep', d, j, i, gap[i]))
                else:
                    used.append(('sep', d, i, j, gap[i]))
                walk(kind, j)
            else:
                if kind == 'a': used.append(('wall', 'x>=0', i))
                elif kind == 'b': used.append(('wall', 'y>=0', i))
                elif kind == 'a2': used.append(('wall', 'x<=L', i))
                elif kind == 'b2': used.append(('wall', 'y<=L', i))
                elif kind == 'p':
                    used.append(('bent_lo', i)); walk('a', i); walk('b', i)
                elif kind == 'p2':
                    used.append(('bent_hi', i)); walk('a2', i); walk('b2', i)
        i = info['ibest']
        walk('p', i); walk('p2', i)
        return used

def candidate_dirs(P, lib=math, grid_deg=0.25):
    """face-normal directions of all squares reduced to [0,pi/2) plus a uniform grid"""
    half = lib.pi/2
    out = []
    for (x, y, ph) in P:
        r = ph % half if lib is math else lib.fmod(lib.fmod(ph, half) + half, half)
        out.append(r)
    k = int(round(90/grid_deg))
    out += [half*t/k for t in range(k+1)]
    return out

def chain_value(P, L, lib=math, tol=1e-9, grid_deg=0.25, refine=True):
    """chain(P) = max over both diagonal classes and candidate directions."""
    best = (-1, None, None, None)
    for cls, Q in (('Q1', P), ('Q2', reflect(P, L))):
        dp = ChainDP(Q, L, lib, tol)
        dirs = candidate_dirs(Q, lib, grid_deg)
        for psi in dirs:
            B, info = dp.bound(psi)
            if B > best[0]:
                best = (B, cls, psi, info)
    if refine and lib is math:
        # golden-section style local refinement around the best direction
        B0, cls, psi0, info0 = best
        Q = P if cls == 'Q1' else reflect(P, L)
        dp = ChainDP(Q, L, lib, tol)
        lo, hi = max(0.0, psi0 - math.radians(grid_deg)), min(math.pi/2, psi0 + math.radians(grid_deg))
        for _ in range(60):
            m1 = lo + (hi-lo)*0.382; m2 = lo + (hi-lo)*0.618
            if dp.bound(m1)[0] > dp.bound(m2)[0]: hi = m2
            else: lo = m1
        for psi in (lo, hi, (lo+hi)/2):
            B, info = dp.bound(psi)
            if B > best[0]: best = (B, cls, psi, info)
    return best
