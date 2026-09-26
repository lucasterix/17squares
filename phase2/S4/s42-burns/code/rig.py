"""PRIMARY rigorous node test (python-flint arb ball arithmetic).

For a box P (tree coordinates, degrees, exact rationals), a sub-word, a branch and a basis R (n row names):
  x0 = B(p0)^{-1} r_R(p0)            (arb point solve; g0 = x0_L)
  Lam  encloses lambda(p) = -B(p)^{-T} e_L  for all p in P   (arb interval solve with B(P))
  D_ik encloses  d_k r_i - sum_j d_k B_ij x0_j  over P        (forward AD over arb, derivatives per radian)
  Gam_k = -sum_i Lam_i D_ik
  bound = g0 - sum_k |Gam_k| H_k - sum_i max(0, -Lam_i) S_i       (H_k half-widths in radians)
Accept iff bound > target (certainly, arb comparison).  Justification: tex Lemma 4.2 (slope form) and
Lemma 4.1 (weak duality with slack penalty)."""
from fractions import Fraction
import numpy as np
from flint import arb, arb_mat, fmpq, ctx
import geom

ctx.prec = 80
PI = arb.pi()
DEG = PI/180
HALF = arb(fmpq(1, 2))
ONE = arb(1)
KBB = arb(fmpq(geom.KAPPA_BB.numerator, geom.KAPPA_BB.denominator))
KFF = arb(fmpq(geom.KAPPA_FF.numerator, geom.KAPPA_FF.denominator))
SLACK = {k: arb(fmpq(v.numerator, v.denominator)) for k, v in geom.SLACK.items()}


def q2arb(x):
    x = Fraction(x)
    return arb(fmpq(x.numerator, x.denominator))


class AD:
    """arb value + sparse gradient {param index: arb}."""
    __slots__ = ('v', 'g')

    def __init__(self, v, g):
        self.v = v
        self.g = g

    def __add__(self, o):
        if isinstance(o, AD):
            g = dict(self.g)
            for k, a in o.g.items():
                g[k] = g[k] + a if k in g else a
            return AD(self.v + o.v, g)
        return AD(self.v + o, self.g)

    __radd__ = __add__

    def __neg__(self):
        return AD(-self.v, {k: -a for k, a in self.g.items()})

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if isinstance(o, AD):
            g = {k: a*o.v for k, a in self.g.items()}
            for k, a in o.g.items():
                g[k] = g[k] + self.v*a if k in g else self.v*a
            return AD(self.v*o.v, g)
        return AD(self.v*o, {k: a*o for k, a in self.g.items()})

    __rmul__ = __mul__


def adcos(x):
    s = x.v.sin()
    return AD(x.v.cos(), {k: -s*a for k, a in x.g.items()})


def adsin(x):
    c = x.v.cos()
    return AD(x.v.sin(), {k: c*a for k, a in x.g.items()})


def acos_(x):
    return x.cos()


def asin_(x):
    return x.sin()


def box_arb(lo, hi):
    """arb enclosure (radians) of the degree interval [lo, hi] (Fractions)."""
    return (q2arb(lo)*DEG).union(q2arb(hi)*DEG)


def check_om_domain(sub, ang):
    """the smooth om formulas require block angles and block-frame differences in (0, pi/2) and
    frame angles / relative angles small; returns True iff certainly satisfied."""
    lim = PI/2
    for q in geom.SUB[sub]['squares']:
        a = ang[q].v if isinstance(ang[q], AD) else ang[q]
        if q in geom.BLOCK:
            if not (a > 0 and a < lim):
                return False
        else:
            if not (a > -lim/2 and a < lim/2):
                return False
    for j in geom.SUB[sub]['links']:
        A, B, kind, N, T = geom.LINKS[j]
        if kind == 'bf':
            blk, frm = (A, B) if A in geom.BLOCK else (B, A)
            a = ang[blk] - ang[frm]
            a = a.v if isinstance(a, AD) else a
            if not (a > 0 and a < lim):
                return False
    return True


def rows_point(sub, branch, p_deg, wanted):
    """rows at the point p_deg (dict param -> Fraction degrees), arb."""
    p = {k: q2arb(v)*DEG for k, v in p_deg.items()}
    ang = geom.angles_from_params(sub, p)
    assert check_om_domain(sub, ang)
    return geom.build_rows(sub, branch, ang, acos_, asin_, HALF, ONE, KBB, KFF, wanted)


def rows_box(sub, branch, lo_deg, hi_deg, wanted):
    """rows over the box as AD (value = enclosure over the box, gradient = derivative enclosures per radian)."""
    params = geom.SUB[sub]['params']
    p = {}
    for k, nm in enumerate(params):
        p[nm] = AD(box_arb(lo_deg[nm], hi_deg[nm]), {k: ONE})
    ang = geom.angles_from_params(sub, p)
    assert check_om_domain(sub, ang)
    return geom.build_rows(sub, branch, ang, adcos, adsin, HALF, ONE, KBB, KFF, wanted)


def slack_type(name):
    return name[0]


def node_test(sub, branch, basis, lo_deg, hi_deg, target):
    """rigorous test; returns (ok, info).  basis: list of n row names (order defines B)."""
    params = geom.SUB[sub]['params']
    n = geom.nvars(sub)
    iL = geom.var_index(sub)['L']
    K = len(params)
    wanted = set(basis)
    if len(wanted) != n:
        return False, dict(why='basis size')
    p0 = {nm: (Fraction(lo_deg[nm]) + Fraction(hi_deg[nm]))/2 for nm in params}
    # point system
    rp = {nm: (co, rhs) for (nm, co, rhs) in rows_point(sub, branch, p0, wanted)}
    B0 = arb_mat(n, n)
    r0 = arb_mat(n, 1)
    for i, nm in enumerate(basis):
        co, rhs = rp[nm]
        for j, v in co.items():
            B0[i, j] = v
        r0[i, 0] = rhs
    try:
        X0 = B0.solve(r0, algorithm='precond')
    except ZeroDivisionError:
        return False, dict(why='singular point')
    g0 = X0[iL, 0]
    e = arb_mat(n, 1)
    e[iL, 0] = -ONE
    try:
        lam0 = B0.transpose().solve(e, algorithm='precond')
    except ZeroDivisionError:
        return False, dict(why='singular point T')
    # box system: B(P), derivative enclosures
    rb = {nm: (co, rhs) for (nm, co, rhs) in rows_box(sub, branch, lo_deg, hi_deg, wanted)}
    H = [(q2arb(hi_deg[nm]) - q2arb(lo_deg[nm]))*DEG*HALF for nm in params]
    hball = [arb(0).union(h).union(-h) for h in H]       # [-H_k, H_k]
    BT = arb_mat(n, n)
    R = arb_mat(n, K)                  # column k: (d_k B(P))^T lam0
    for i, nm in enumerate(basis):
        co, rhs = rb[nm]
        li0 = lam0[i, 0]
        for j, v in co.items():
            if isinstance(v, AD):
                BT[j, i] = v.v
                for k, a in v.g.items():
                    R[j, k] = R[j, k] + a*li0
            else:
                BT[j, i] = v
    # slope form for the duals, per parameter:
    #   lambda(p) = lam0 - sum_k [B(p)^{-T} (S_k)^T lam0] (p_k - p0_k),  S_k entries in d_k B(P)
    try:
        Y = BT.solve(R, algorithm='precond')
    except ZeroDivisionError:
        return False, dict(why='singular box')
    Lam = arb_mat(n, 1)
    for i in range(n):
        acc = lam0[i, 0]
        for k in range(K):
            acc = acc - Y[i, k]*hball[k]
        Lam[i, 0] = acc
    # D_ik and Gamma_k
    Gam = [arb(0)]*K
    for i, nm in enumerate(basis):
        co, rhs = rb[nm]
        Di = {}
        if isinstance(rhs, AD):
            for k, a in rhs.g.items():
                Di[k] = a
        for j, v in co.items():
            if isinstance(v, AD):
                for k, a in v.g.items():
                    t = a*X0[j, 0]
                    Di[k] = Di[k] - t if k in Di else -t
        li = Lam[i, 0]
        for k, d in Di.items():
            Gam[k] = Gam[k] - li*d
    loss = arb(0)
    loss_k = []
    for k in range(K):
        t = abs(Gam[k])*H[k]
        loss = loss + t
        loss_k.append(float(t.upper().mid()))
    pen = arb(0)
    negrows = []
    zero = arb(0)
    score = list(loss_k)
    for i, nm in enumerate(basis):
        li = Lam[i, 0]
        if not (li > 0):
            Si = SLACK[slack_type(nm)]
            pen = pen + zero.max(-li)*Si
            negrows.append((i, float(li.lower().mid())))
            sf = float(Si.mid())
            for k in range(K):
                score[k] += sf*float((abs(Y[i, k])*H[k]).upper().mid())
    tot = g0 - loss - pen
    ok = bool(tot > q2arb(target))
    info = dict(g0=float(g0.mid()), loss=float(loss.mid()), pen=float(pen.mid()), tot_lo=float(tot.lower().mid()),
                loss_k=loss_k, negrows=negrows, score=score)
    return ok, info
