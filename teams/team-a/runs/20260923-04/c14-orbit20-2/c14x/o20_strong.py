"""o20_strong.py -- NEW (worker c14-orbit20): the strengthened relaxation R14X+ for the
constant hole structures, producer side.  Every addition is a NECESSARY condition for an
actual packing of C14^c (proofs: ../ORBIT20.md, Lemmas W+, S1, S2).  The independent
verifier ../o20_verify.py re-derives every row from its name with its own code.

Additions (coupled mode only; enabled by env C14X_STRONG, a comma list of wl,aa,ta):
  wl  tightened core-centre boxes (Lemma W+): on every line of the open band C_k (resp. C_l)
      the A squares of column k (row l) have disjoint open chords of length >= 1 containing
      their core chords, ordered like the cores, inside (0,V).  Hence
          q_{kl} >= #below,  q_{kl} + s <= V - #above,  q_{kl'} - q_{kl} >= s + #between (l<l'),
      and the same for p along rows.  Combined with Fix, W1 and W2 (sigma0) by Bellman-Ford.
  aa  'aa:a:b' for every pair of cores a<b (A squares, tilt <= 1/64):  8 options
          x<sx><sy>:  sx*(X_b-X_a) + sy*(Y_b-Y_a)/64 >= 1
          y<sy><sx>:  sy*(Y_b-Y_a) + sx*(X_b-X_a)/64 >= 1
  ta  'ta:i:c' for every T square i and core c (full A square vs T square): 12 options
          u+/u-/v+/v-:  +-n.(C - z_i) >= (1+W_i)/2,  n in {u_i, v_i}
          x<sx><sy>:    sx*(X_c-x_i) + sy*(Y_c-y_i)/64 >= (1+W_i)/2
          y<sy><sx>:    sy*(Y_c-y_i) + sx*(X_c-x_i)/64 >= (1+W_i)/2
      W_i = w_i.lo*(1 - EPS^2/2) - |c_i - a_i|.hi * EPS, EPS = 1/64 (lower bound of
      min_{|tau|<=EPS} w(t_i - tau) over the tilt box).
"""
import os
from fractions import Fraction as F

from c14x_common import V, S, D

EPS = F(1, 64)
SIG0 = 1 - D / 64
IOTA = (1 - S) / 2
STRONG = set(x for x in os.environ.get("C14X_STRONG", "").split(",") if x)
# optional restriction of the aa pairs (e.g. "12:21,01:10"); dropping disjunctions only weakens
# the relaxation, so any subset is sound.  Empty = all pairs.
AA_PAIRS = set(tuple(p.split(":")) for p in os.environ.get("C14X_AA_PAIRS", "").split(",") if p)
TA_CORES = set(x for x in os.environ.get("C14X_TA_CORES", "").split(",") if x)


def tightened_bounds(holes):
    """(plo, phi, qlo, qhi) per occupied cell: bounds of the core corner p (x) and q (y) from
    Fix, W1, W2 (all same-row / same-column pairs, sigma0) and, if 'wl', Lemma W+."""
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
    res = {}
    for axis in (0, 1):
        lo, hi = {}, {}
        for c in occ:
            idx = c[axis]
            lo[c] = max(idx * S, IOTA)
            hi[c] = min(idx * S + D, V - S - IOTA)
        edges = []                                 # (c1, c2, g): var(c2) - var(c1) >= g
        for c1 in occ:
            for c2 in occ:
                if c1[1 - axis] == c2[1 - axis] and c1[axis] < c2[axis]:
                    g = SIG0
                    if "wl" in STRONG:
                        nb = sum(1 for c in occ if c[1 - axis] == c1[1 - axis] and c1[axis] < c[axis] < c2[axis])
                        g = max(g, S + nb)
                    edges.append((c1, c2, g))
        if "wl" in STRONG:
            for c in occ:
                below = sum(1 for e in occ if e[1 - axis] == c[1 - axis] and e[axis] < c[axis])
                above = sum(1 for e in occ if e[1 - axis] == c[1 - axis] and e[axis] > c[axis])
                lo[c] = max(lo[c], F(below))
                hi[c] = min(hi[c], V - S - above)
        changed = True
        while changed:
            changed = False
            for c1, c2, g in edges:
                if lo[c1] + g > lo[c2]:
                    lo[c2] = lo[c1] + g
                    changed = True
                if hi[c2] - g < hi[c1]:
                    hi[c1] = hi[c2] - g
                    changed = True
        for c in occ:
            assert lo[c] <= hi[c], ("empty box", c, axis)
            res.setdefault(c, [None] * 4)
            res[c][2 * axis] = lo[c]
            res[c][2 * axis + 1] = hi[c]
    return res


def core_centre_boxes(holes):
    b = tightened_bounds(holes)
    return {f"{k}{l}": (v[0] + S / 2, v[1] + S / 2, v[2] + S / 2, v[3] + S / 2) for (k, l), v in b.items()}


def wmin_lb(T):
    """lower bound of min_{|tau|<=EPS} w(t - tau) over the tilt box of T (c14x_geom.Tilt)."""
    cma = T.c - T.a                                   # Iv
    return T.w.lo * (1 - EPS * EPS / 2) - cma.mag() * EPS


def add_rows(P, only=None):
    """append the aa and ta disjunctions to a coupled Problem P (after P._build).
    [c14-orbit20-2 change] only: optional set of disjunction names; if given, only those are built
    (used by o20_bnb.child_problem to rebuild the disjunctions touched by a spatial split)."""
    from c14x_geom import Iv, dot
    if P.empty or not P.coupled:
        return
    z = P.zeta
    one = Iv(F(1))
    if "aa" in STRONG:
        ks = P.ckeys
        for ia, a in enumerate(ks):
            for b in ks[ia + 1:]:
                if AA_PAIRS and (a, b) not in AA_PAIRS:
                    continue
                if only is not None and f"aa:{a}:{b}" not in only:
                    continue
                Xa, Ya = P.cvar[a], P.cvar[a] + 1
                Xb, Yb = P.cvar[b], P.cvar[b] + 1
                A, B = P.cores[a], P.cores[b]
                # quick skip: boxes guarantee max(|dX|,|dY|) >= 1 + V/64 (then every realisation
                # satisfies some option; dropping a disjunction only weakens the relaxation)
                gx = max(B[0] - A[1], A[0] - B[1])
                gy = max(B[2] - A[3], A[2] - B[3])
                if max(gx, gy) >= 1 + V / 64:
                    continue
                dX0 = z[Xb] - z[Xa]
                dY0 = z[Yb] - z[Ya]
                opts = []
                for prim in ("x", "y"):
                    for s1 in (1, -1):
                        for s2 in (1, -1):
                            # prim x: s1*dX + s2*dY/64 >= 1  <=>  -s1*(dXb - dXa) - s2/64*(dYb - dYa) <= s1*dX0 + s2*dY0/64 - 1
                            if prim == "x":
                                cx, cy = F(s1), F(s2) * EPS
                            else:
                                cx, cy = F(s2) * EPS, F(s1)
                            coef = {Xb: Iv(-cx), Xa: Iv(cx), Yb: Iv(-cy), Ya: Iv(cy)}
                            rho = Iv(cx * dX0 + cy * dY0 - 1)
                            on = f"{prim}{'+' if s1 > 0 else '-'}{'+' if s2 > 0 else '-'}"
                            opts.append((on, [(f"aa:{a}:{b}:{on}", (coef, rho))]))
                P.disj.append((f"aa:{a}:{b}", opts))
    if "ta" in STRONG:
        hs = S / 2
        for i in range(P.N):
            T = P.T[i]
            X, Y = 2 * i, 2 * i + 1
            W = wmin_lb(T)
            K = (1 + W) / 2
            for key in sorted(P.cores):
                if TA_CORES and key not in TA_CORES:
                    continue
                if only is not None and f"ta:{i}:{key}" not in only:
                    continue
                cxl, cxh, cyl, cyh = P.cores[key]
                if (P.Zlo[X] - T.w.hi / 2 >= cxh + F(1, 2) + EPS or P.Zhi[X] + T.w.hi / 2 <= cxl - F(1, 2) - EPS or
                        P.Zlo[Y] - T.w.hi / 2 >= cyh + F(1, 2) + EPS or P.Zhi[Y] + T.w.hi / 2 <= cyl - F(1, 2) - EPS):
                    continue
                CX, CY = P.cvar[key], P.cvar[key] + 1
                dz = (z[CX] - z[X], z[CY] - z[Y])            # centre of C - z at the box centre
                opts = []
                for kname, n in (("u", T.u), ("v", T.v)):
                    for g in (1, -1):
                        # g*n.(C - z) >= K  <=>  -g n.dC + g n.dz_i <= g n.(zetaC - zeta_i) - K
                        coef = {CX: n[0] * (-g), CY: n[1] * (-g), X: n[0] * g, Y: n[1] * g}
                        rho = dot(n, dz) * g - K
                        on = f"{kname}{'+' if g > 0 else '-'}"
                        opts.append((on, [(f"ta:{i}:{key}:{on}", (coef, rho))]))
                for prim in ("x", "y"):
                    for s1 in (1, -1):
                        for s2 in (1, -1):
                            if prim == "x":
                                cx, cy = F(s1), F(s2) * EPS
                            else:
                                cx, cy = F(s2) * EPS, F(s1)
                            # cx*(Xc - x) + cy*(Yc - y) >= K
                            coef = {CX: Iv(-cx), X: Iv(cx), CY: Iv(-cy), Y: Iv(cy)}
                            rho = Iv(cx * dz[0] + cy * dz[1]) - K
                            on = f"{prim}{'+' if s1 > 0 else '-'}{'+' if s2 > 0 else '-'}"
                            opts.append((on, [(f"ta:{i}:{key}:{on}", (coef, rho))]))
                P.disj.append((f"ta:{i}:{key}", opts))
