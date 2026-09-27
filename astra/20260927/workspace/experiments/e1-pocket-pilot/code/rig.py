"""PRIMARY rigorous node test for the E1 word LPs (python-flint arb ball arithmetic).

Rows (word.build_rows):  a_i(p) . zeta <= r_i(p),  r_i = rs_i(p) + vc_i |sin va_i(p)|  (V part separated).
For a box P (tree coordinates, degrees, exact rationals), a model, a branch and a basis R (n row names):
  x0   = B(p0)^{-1} rs_R(p0)                 (arb point solve; gs0 = x0_L)
  lam0 = -B(p0)^{-T} e_L
  Lam  encloses lambda(p) = -B(p)^{-T} e_L for all p in P  (slope form, Y = B(P)^{-T} (d_k B(P))^T lam0)
  D_ik encloses d_k rs_i - sum_j d_k B_ij x0_j over P;  Gam_k = -sum_i Lam_i D_ik
  V_i  = (-vc_i Lam_i) * [min_P |sin va_i|, max_P |sin va_i|]
  bound = gs0 - sum_k |Gam_k| H_k + sum_i lower(V_i) - sum_i max(0, -Lam_i) S_t(i)
Accept iff bound > target (certainly).  Justification: tex Lemmas wd (weak duality with slack penalty),
slope (slope form for the smooth part) and vpart (direct enclosure of the V part)."""
from fractions import Fraction
from flint import arb, arb_mat, fmpq, ctx
import word

ctx.prec = 96
PI = arb.pi()
DEG = PI/180
HALF = arb(fmpq(1, 2))
ONE = arb(1)
ZERO = arb(0)
# slack bounds S_t (tex Lemma slack; valid for packings of the type with L <= 4.677)
SLACK_Q = {'W': Fraction(368, 100), 'S': Fraction(425, 100), 'M': Fraction(425, 100), 'T': Fraction(25, 10),
           'N': Fraction(65, 10)}
SLACK = {k: arb(fmpq(v.numerator, v.denominator)) for k, v in SLACK_Q.items()}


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

    def __truediv__(self, o):
        if isinstance(o, AD):
            inv = ONE/o.v
            g = {k: a*inv for k, a in self.g.items()}
            q = self.v*inv
            for k, a in o.g.items():
                t = -q*inv*a
                g[k] = g[k] + t if k in g else t
            return AD(q, g)
        return AD(self.v/o, {k: a/o for k, a in self.g.items()})


def adcos(x):
    if not isinstance(x, AD):
        return x.cos()
    s = x.v.sin()
    return AD(x.v.cos(), {k: -s*a for k, a in x.g.items()})


def adsin(x):
    if not isinstance(x, AD):
        return x.sin()
    c = x.v.cos()
    return AD(x.v.sin(), {k: c*a for k, a in x.g.items()})


def val(x):
    return x.v if isinstance(x, AD) else x


def box_arb(lo, hi):
    return (q2arb(lo)*DEG).union(q2arb(hi)*DEG)


# ---------------------------------------------------------------- models
MODELS = {
    'full': dict(name='full', squares=word.SQUARES, links=tuple(word.LINKS),
                 merge=('b38', 'b80', 'b05', 'f26', 'f1112', 'f1116'),
                 params=word.PARAMS),
    'chain': dict(name='chain', squares=(2, 6, 3, 8, 0, 14), links=('f26', 'x36', 'b38', 'b80', 'x014'), merge=(),
                  params=('th', 'r38', 'r80', 'd2', 'd6', 'd14')),
}


def spec(model):
    return model if isinstance(model, dict) else MODELS[model]


def submodel(model, squares):
    """sub-model: only the given squares (subset of the model's), the model's links with both ends kept,
    containment of the kept squares; same parameters and merge set.  A relaxation of the model's LP."""
    M = spec(model)
    sq = tuple(q for q in M['squares'] if q in set(squares))
    links = tuple(j for j in M['links'] if word.LINKS[j][0] in sq and word.LINKS[j][1] in sq)
    return dict(squares=sq, links=links, merge=M['merge'], params=M['params'], name=M.get('name', 'sub'))


def model_pp(model):
    M = spec(model)
    return tuple(j for j in M['links'] if j in word.PP and j not in M['merge'])


def nvars(model):
    return 2*len(spec(model)['squares']) + 1


def check_domain(model, ang):
    """formulas require: block angles and phi7 in (0, pi/2); frame angles in (-pi/4, pi/4); bf/pf/pb angle
    differences in (0, pi/2); bb/ff relative angles in (-pi/4, pi/4).  True iff certainly satisfied."""
    M = spec(model)
    lim = PI/2
    for q in M['squares']:
        a = val(ang[q])
        if q in word.FRAME:
            if not (a > -lim/2 and a < lim/2):
                return False
        else:
            if not (a > 0 and a < lim):
                return False
    for j in M['links']:
        A, B, kind, N, T = word.LINKS[j]
        if kind == 'bf':
            blk, frm = (A, B) if A in word.BLOCK else (B, A)
            a = val(ang[blk] - ang[frm])
        elif kind == 'pf':
            a = val(ang[7] - ang[B if A == 7 else A])
        elif kind == 'pb':
            a = val(ang[8] - ang[7])
            if not (a > -lim and a < lim):
                return False
            continue
        else:
            a = val(ang[B] - ang[A])
            if not (a > -lim/2 and a < lim/2):
                return False
            continue
        if not (a > 0 and a < lim):
            return False
    return True


def params_arb_point(model, p_deg):
    P = {k: ZERO for k in word.PARAMS}
    for k in spec(model)['params']:
        P[k] = q2arb(p_deg[k])*DEG
    return P


def params_arb_box(model, lo_deg, hi_deg):
    P = {k: ZERO for k in word.PARAMS}
    for i, k in enumerate(spec(model)['params']):
        P[k] = AD(box_arb(lo_deg[k], hi_deg[k]), {i: ONE})
    return P


def rows_point(model, branch, p_deg, wanted):
    M = spec(model)
    P = params_arb_point(model, p_deg)
    ang = word.angles_from_params(P)
    if not check_domain(model, ang):
        raise ValueError('domain')
    return word.build_rows(branch, ang, adcos, adsin, HALF, ONE, None, links=M['links'], squares=M['squares'],
                           wanted=wanted, merge=M['merge'], params=P)


def rows_box(model, branch, lo_deg, hi_deg, wanted):
    M = spec(model)
    P = params_arb_box(model, lo_deg, hi_deg)
    ang = word.angles_from_params(P)
    if not check_domain(model, ang):
        raise ValueError('domain')
    return word.build_rows(branch, ang, adcos, adsin, HALF, ONE, None, links=M['links'], squares=M['squares'],
                           wanted=wanted, merge=M['merge'], params=P)


def fold_v(rp, rb):
    """V parts on boxes where the sign of alpha_i is fixed (lower >= 0 or upper <= 0) are smooth there:
    |sin a| = sigma sin a; fold them into the smooth right side of BOTH the point and the box row (tex Remark fold)."""
    for nm in list(rb):
        _, co, rs, vc, va = rb[nm]
        if not vc:
            continue
        a = val(va)
        if a.lower() >= 0:
            sg = 1
        elif a.upper() <= 0:
            sg = -1
        else:
            continue
        vcs = vc if isinstance(vc, arb) else q2arb(vc)
        rb[nm] = (nm, co, rs + (vcs*sg)*adsin(va), 0, None)
        _, cop, rsp, vcp, vap = rp[nm]
        rp[nm] = (nm, cop, rsp + (vcs*sg)*adsin(vap), 0, None)


def abs_sin_range(a):
    """enclosure [m, M] of |sin x| for x in the arb ball a (|x| < pi/2 assumed and checked)."""
    lo = a.lower()
    hi = a.upper()
    if not (lo > -PI/2 and hi < PI/2):
        raise ValueError('abs_sin domain')
    amax = abs(lo).max(abs(hi))
    Mx = amax.sin()
    if lo > 0:
        m = lo.sin()
    elif hi < 0:
        m = (-hi).sin()
    else:
        m = ZERO
    return m.union(Mx)


LU_Q = None          # rational bound U_loc of the extra row 'LU' (L <= U_loc), set by the localisation driver
SLACK_Q['U'] = Fraction(7, 10)   # slack of LU: U_loc - L <= U_loc - 4 < 0.7 (16 unit squares need L >= 4)
SLACK['U'] = arb(fmpq(7, 10))


def lu_row(model, iL):
    """extra row  L <= U_loc  (name 'LU')."""
    return ('LU', {iL: ONE}, q2arb(LU_Q), 0, None)


def node_test(model, branch, basis, lo_deg, hi_deg, target, obj=None):
    """obj = (variable index j, sign s): certify  s*zeta_j >= target  (default: (L index, +1), i.e. L >= target)."""
    return _node_test(model, branch, basis, lo_deg, hi_deg, target, obj)


def _node_test(model, branch, basis, lo_deg, hi_deg, target, obj):
    """rigorous test; returns (ok, info).  basis: list of n row names (order defines B)."""
    params = spec(model)['params']
    n = nvars(model)
    iL = n - 1
    K = len(params)
    wanted = set(basis)
    if len(wanted) != n or len(basis) != n:
        return False, dict(why='basis size')
    p0 = {nm: (Fraction(lo_deg[nm]) + Fraction(hi_deg[nm]))/2 for nm in params}
    try:
        rp = {r[0]: r for r in rows_point(model, branch, p0, wanted)}
        rb = {r[0]: r for r in rows_box(model, branch, lo_deg, hi_deg, wanted)}
    except ValueError as ex:
        return False, dict(why=str(ex))
    fold_v(rp, rb)
    if 'LU' in wanted:
        if LU_Q is None:
            return False, dict(why='LU without U_loc')
        rp['LU'] = lu_row(model, iL)
        rb['LU'] = lu_row(model, iL)
    oj, osg = (iL, 1) if obj is None else obj
    if len(rp) != n or len(rb) != n:
        return False, dict(why='missing rows')
    B0 = arb_mat(n, n)
    r0 = arb_mat(n, 1)
    for i, nm in enumerate(basis):
        _, co, rs, vc, va = rp[nm]
        for j, v in co.items():
            B0[i, j] = val(v)
        r0[i, 0] = val(rs)
    try:
        X0 = B0.solve(r0, algorithm='precond')
        e = arb_mat(n, 1)
        e[oj, 0] = -ONE if osg == 1 else ONE
        lam0 = B0.transpose().solve(e, algorithm='precond')
    except ZeroDivisionError:
        return False, dict(why='singular point')
    gs0 = X0[oj, 0] if osg == 1 else -X0[oj, 0]
    H = [(q2arb(hi_deg[nm]) - q2arb(lo_deg[nm]))*DEG*HALF for nm in params]
    hball = [ZERO.union(h).union(-h) for h in H]
    BT = arb_mat(n, n)
    R = arb_mat(n, K)
    for i, nm in enumerate(basis):
        _, co, rs, vc, va = rb[nm]
        li0 = lam0[i, 0]
        for j, v in co.items():
            if isinstance(v, AD):
                BT[j, i] = v.v
                for k, a in v.g.items():
                    R[j, k] = R[j, k] + a*li0
            else:
                BT[j, i] = v
    try:
        Y = BT.solve(R, algorithm='precond')
    except ZeroDivisionError:
        return False, dict(why='singular box')
    Lam = []
    for i in range(n):
        acc = lam0[i, 0]
        for k in range(K):
            acc = acc - Y[i, k]*hball[k]
        Lam.append(acc)
    Gam = [ZERO]*K
    vsum = ZERO
    for i, nm in enumerate(basis):
        _, co, rs, vc, va = rb[nm]
        Di = {}
        if isinstance(rs, AD):
            for k, a in rs.g.items():
                Di[k] = a
        for j, v in co.items():
            if isinstance(v, AD):
                for k, a in v.g.items():
                    t = a*X0[j, 0]
                    Di[k] = Di[k] - t if k in Di else -t
        li = Lam[i]
        for k, d in Di.items():
            Gam[k] = Gam[k] - li*d
        if vc:
            try:
                sr = abs_sin_range(val(va))
            except ValueError:
                return False, dict(why='vdomain')
            vcv = vc if isinstance(vc, arb) else q2arb(vc)
            vsum = vsum + (-vcv*li)*sr
    loss = ZERO
    loss_k = []
    for k in range(K):
        t = abs(Gam[k])*H[k]
        loss = loss + t
        loss_k.append(float(t.upper().mid()))
    pen = ZERO
    negrows = []
    score = list(loss_k)
    for i, nm in enumerate(basis):
        li = Lam[i]
        if not (li > 0):
            Si = SLACK['U'] if nm == 'LU' else SLACK[nm[0]]
            pen = pen + ZERO.max(-li)*Si
            negrows.append((nm, float(li.lower().mid())))
            sf = float(Si.mid())
            for k in range(K):
                score[k] += sf*float((abs(Y[i, k])*H[k]).upper().mid())
    tot = gs0 - loss + vsum.lower() - pen
    ok = bool(tot > q2arb(target))
    info = dict(gs0=float(gs0.mid()), loss=float(loss.mid()), vpart=float(vsum.lower().mid()), pen=float(pen.mid()),
                tot_lo=float(tot.lower().mid()), loss_k=loss_k, negrows=negrows, score=score)
    return ok, info
