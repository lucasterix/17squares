#!/usr/bin/env python
"""rv-semi-e1: OWN independent spot-checker for the SEMI-E1 node certificates of p2-s13-semi.

Written from the tex (semi_e1.tex Lemma 3.2 "node lemma", Def. 2.1, Def. 3.1, Sec. 4 domain decomposition) and the
LE1 chart tables only; shares no code with the producer or with checkers A, B, C.
  * E1: own exact-Fraction bisection of P_t inside the JSON's isolating interval (+ own uniqueness check via the
    sign-definite derivative), then mpmath.iv (60 digits) interval Horner for the K-elements; U from the closed form,
    intersected with the JSON's U interval.
  * rows: built SYMBOLICALLY in sympy from the row ids (vertex form), gradients and Hessians by SYMBOLIC differentiation
    (a third derivative path: A uses closed forms, B and C forward AD); enclosures at the node centre and Hessian
    bounds over B(r) by natural interval extension (mpmath.iv), endpoints rounded outward to the 2^-120 grid.
  * chart B': own transcription of LE1 Tables (fixed rows 0-34, six multi-line pairs), own check that all 63 rows
    vanish at E1 and that systems.json is a partition of the own 128 branches (and of the 3 x 128 relaxations).
  * replay: exact Fraction arithmetic (no rounding at all except the beta grid 2^-40 required by the lemma).
  * tiling: own path decoder, containment, exact volume, pairwise disjoint interiors (+ central box).
Usage: spot.py job <run dir> <mode leaves|level|central> <DL> [delta_k] [--profile D03|D05] [--leaves p1,p2,...]
       [--random k --seed s] [--tight k] [--out file.json]
Exit 0 iff every checked leaf verifies (and, for full runs, the tiling).
"""
import sys, os, json, time, random, hashlib, glob
from fractions import Fraction
import numpy as np
import sympy as sp
import mpmath
from mpmath import iv

iv.dps = 60
mpmath.mp.dps = 60          # mpmath.mpf(int) must be exact for 190-bit integers (asserted in IV)
GRID = 1 << 120
E1PATH = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'
E1SHA = 'c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b'
SYSPATH = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s13-semi/data/systems.json'


def log(*a):
    print(*a, flush=True)


# ----------------------------------------------------------------------------- exact <-> interval helpers
def mpf_to_frac(x):
    if hasattr(x, '_mpi_'):                 # degenerate interval endpoint (ivmpf): both raw endpoints must agree
        a, b = x._mpi_
        assert a == b, 'non-degenerate endpoint'
        s, man, exp, bc = a
    else:
        s, man, exp, bc = x._mpf_
    assert bc >= 0 and man >= 0, 'special mpf value'
    f = Fraction(int(man)) * (Fraction(2) ** int(exp))
    return -f if s else f


def fr_lo(x):   # Fraction <= x (x mpf), on the 2^-120 grid
    f = mpf_to_frac(x)
    return Fraction((f.numerator * GRID) // f.denominator, GRID)


def fr_hi(x):
    f = mpf_to_frac(x)
    return Fraction(-((-f.numerator * GRID) // f.denominator), GRID)


PBITS = 190
TWOP = 1 << PBITS
assert iv.prec >= 199, 'need >= 199 bits so that 190-bit integers are exact mpf values'


def IV(fr):     # rigorous interval enclosure of a Fraction: [floor(fr 2^PB), ceil(fr 2^PB)] / 2^PB with exact ints
    fr = Fraction(fr)
    nb = (abs(fr.numerator) // fr.denominator).bit_length()
    assert nb < 190, 'fraction too large'
    PB = 196 - nb
    twop = 1 << PB
    lo_i = (fr.numerator * twop) // fr.denominator
    hi_i = -((-fr.numerator * twop) // fr.denominator)
    lo_m, hi_m = mpmath.mpf(lo_i), mpmath.mpf(hi_i)
    assert mpf_to_frac(lo_m) == lo_i and mpf_to_frac(hi_m) == hi_i, 'inexact int -> mpf'
    return iv.mpf([lo_m, hi_m]) / twop


def ivbox(fr):  # [-fr, fr]
    a = IV(fr)
    return iv.mpf([-a.b, a.b])


# ----------------------------------------------------------------------------- E1 (own)
raw = open(E1PATH, 'rb').read()
assert hashlib.sha256(raw).hexdigest() == E1SHA, 'e1_exact.json hash'
E = json.loads(raw)
PT = [Fraction(c) for c in E['P_t_desc']]                    # descending


def polyval_desc(desc, t):
    r = Fraction(0)
    for c in desc:
        r = r * t + c
    return r


def horner_desc_interval(desc, a, b):
    """exact Fraction enclosure of a polynomial with descending coefficients on [a, b], 0 < a < b"""
    lo = hi = Fraction(0)
    for c in desc:
        p = (lo * a, lo * b, hi * a, hi * b)
        lo, hi = min(p) + c, max(p) + c
    return lo, hi


ta, tb = [Fraction(x) for x in E['t0_isolating_interval']]
assert 0 < ta < tb < 1 and polyval_desc(PT, ta) < 0 < polyval_desc(PT, tb), 'no sign change'
n = len(PT) - 1
DPT = [PT[k] * (n - k) for k in range(n)]                     # derivative, descending
dlo, dhi = horner_desc_interval(DPT, ta, tb)
assert dlo > 0, 'P_t not increasing on the isolating interval (uniqueness check)'
for _ in range(160):                                          # refine to ~2^-300
    m = (ta + tb) / 2
    v = polyval_desc(PT, m)
    if v < 0:
        ta = m
    elif v > 0:
        tb = m
    else:
        ta = tb = m
        break
T = iv.mpf([IV(ta).a, IV(tb).b])


def kval(coefs_asc):
    r = iv.mpf(0)
    for c in reversed(coefs_asc):
        r = r * T + IV(Fraction(c))
    return r


SQ = {}
for s in E['squares']:
    SQ[s['i']] = tuple(kval(s[k]) for k in ('x', 'y', 'cos', 'sin'))
for i in range(17):
    x, y, c, s_ = SQ[i]
    one = c * c + s_ * s_
    assert one.a <= 1 <= one.b, 'cos^2+sin^2 != 1 for square %d' % i
UU = (T + 1) * (T + 5) / (1 + 2 * T - T * T)
ua, ub = [Fraction(x) for x in E['U_isolating_interval']]
UJ = iv.mpf([IV(ua).a, IV(ub).b])
assert UU.a <= UJ.b and UJ.a <= UU.b, 'U closed form inconsistent with the U interval'
UU = iv.mpf([max(UU.a, UJ.a), min(UU.b, UJ.b)])
assert float(UU.delta) < 1e-40

# ----------------------------------------------------------------------------- chart B' (own transcription of LE1)
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
VARS = ['%d:%s' % (i, c) for i in CORE for c in 'xyt']
VI = {v: k for k, v in enumerate(VARS)}
POSE = ['0:t', '3:t', '8:t', '7:t']
PID = [VI[v] for v in POSE]
FIB = [k for k in range(39) if k not in PID]
FIXED = ['wall:1:0:y<=L', 'wall:1:1:x>=0', 'wall:1:1:y<=L', 'wall:1:2:x>=0', 'wall:5:3:x<=L', 'wall:6:1:x>=0',
         'wall:6:2:x>=0', 'wall:10:0:y<=L', 'wall:10:1:y<=L', 'wall:11:0:x<=L', 'wall:11:2:y>=0', 'wall:11:3:y>=0',
         'wall:11:3:x<=L', 'wall:12:2:y>=0', 'wall:12:3:y>=0', 'wall:14:0:x<=L', 'wall:14:0:y<=L', 'wall:14:1:y<=L',
         'wall:14:3:x<=L', 'wall:15:1:x>=0', 'wall:15:2:x>=0', 'wall:16:0:x<=L', 'wall:16:3:x<=L',
         'strut:8:3:16:1', 'strut:3:3:12:1', 'shelfmid:6',
         'pair:0:1:10:3', 'pair:0:0:14:2', 'pair:7:1:1:3', 'pair:3:2:6:0', 'pair:3:1:15:3', 'pair:16:1:5:2',
         'pair:8:1:7:3', 'pair:7:0:10:2', 'pair:7:2:15:0']
MULTI = [[['pair:0:3:5:0', 'pair:0:3:5:1'], ['pair:5:1:0:2', 'pair:5:1:0:3']],
         [['pair:0:2:8:0', 'pair:0:2:8:3'], ['pair:8:0:0:1', 'pair:8:0:0:2']],
         [['pair:3:0:8:1', 'pair:3:0:8:2'], ['pair:8:2:3:0', 'pair:8:2:3:3']],
         [['pair:11:2:12:0', 'pair:11:2:12:3'], ['pair:12:0:11:1', 'pair:12:0:11:2']],
         [['pair:11:1:16:2', 'pair:11:1:16:3'], ['pair:16:3:11:0', 'pair:16:3:11:1']],
         [['pair:12:0:16:1', 'pair:12:0:16:2'], ['pair:12:1:16:2', 'pair:12:1:16:3'],
          ['pair:16:2:12:0', 'pair:16:2:12:3'], ['pair:16:3:12:0', 'pair:16:3:12:1']]]
TIGHT3 = ['pair:3:2:6:0', 'pair:3:1:15:3', 'pair:8:1:7:3']
ALT = {'6:0:3': ['pair:6:0:3:%d' % k for k in range(4)], '15:0:3': ['pair:15:0:3:%d' % k for k in range(4)],
       '7:3:8': ['pair:7:3:8:%d' % k for k in range(4)]}
import itertools
BRANCHES = []
for sel in itertools.product(*[range(len(o)) for o in MULTI]):
    BRANCHES.append(list(FIXED) + [r for o, s in zip(MULTI, sel) for r in o[s]])
assert len(BRANCHES) == 128 and all(len(b) == 47 for b in BRANCHES)

# ----------------------------------------------------------------------------- rows: sympy, symbolic derivatives
DX = {i: sp.Symbol('dx%d' % i) for i in CORE}
DY = {i: sp.Symbol('dy%d' % i) for i in CORE}
PH = {i: sp.Symbol('ph%d' % i) for i in CORE}
XE = {i: sp.Symbol('XE%d' % i) for i in CORE}
YE = {i: sp.Symbol('YE%d' % i) for i in CORE}
CE = {i: sp.Symbol('CE%d' % i) for i in CORE}
SE = {i: sp.Symbol('SE%d' % i) for i in CORE}
USYM = sp.Symbol('UU')
HALF = sp.Rational(1, 2)
EPS = [(1, 1), (-1, 1), (-1, -1), (1, -1)]


def pose_sym(i):
    X = XE[i] + DX[i]
    Y = YE[i] + DY[i]
    C = CE[i] * sp.cos(PH[i]) - SE[i] * sp.sin(PH[i])
    S = SE[i] * sp.cos(PH[i]) + CE[i] * sp.sin(PH[i])
    return X, Y, C, S


def vertex_sym(i, k):
    X, Y, C, S = pose_sym(i)
    e1, e2 = EPS[k]
    return X + (e1 * C - e2 * S) * HALF, Y + (e1 * S + e2 * C) * HALF


def normal_sym(i, m):
    X, Y, C, S = pose_sym(i)
    return [(C, S), (-S, C), (-C, -S), (S, -C)][m]


def row_sym(rid):
    """(expr, aL, squares involved)"""
    f = rid.split(':')
    if f[0] == 'wall':
        i, k, w = int(f[1]), int(f[2]), f[3]
        vx, vy = vertex_sym(i, k)
        return {'x>=0': (vx, 0), 'y>=0': (vy, 0), 'x<=L': (USYM - vx, 1), 'y<=L': (USYM - vy, 1)}[w] + ([i],)
    if f[0] in ('pair', 'strut'):
        o, m, q, k = int(f[1]), int(f[2]), int(f[3]), int(f[4])
        nx, ny = normal_sym(o, m)
        Xo, Yo, _, _ = pose_sym(o)
        vx, vy = vertex_sym(q, k)
        off = HALF if f[0] == 'pair' else sp.Rational(3, 2)
        return nx * (vx - Xo) + ny * (vy - Yo) - off, 0, [o, q]
    if rid == 'shelfmid:6':
        X, Y, C, S = pose_sym(6)
        return Y - C * HALF - 1, 0, [6]
    raise ValueError(rid)


MODS = [{'cos': iv.cos, 'sin': iv.sin}, 'math']
ROWS = {}


def asiv(x):
    """lambdify returns Python ints/floats for constant expressions; ints and the dyadic floats 0.5, 1.5 are exact"""
    if hasattr(x, '_mpi_'):
        return x
    if isinstance(x, float):
        assert x == Fraction(x) and Fraction(x).denominator <= 4, 'non-dyadic float constant'
    return iv.mpf(x)


def row_funcs(rid):
    if rid in ROWS:
        return ROWS[rid]
    expr, aL, sqs = row_sym(rid)
    vars_ = [v for i in sqs for v in (DX[i], DY[i], PH[i])]
    consts = [c for i in sqs for c in (XE[i], YE[i], CE[i], SE[i])] + [USYM]
    args = vars_ + consts
    fval = sp.lambdify(args, expr, modules=MODS)
    grads = [sp.lambdify(args, sp.diff(expr, v), modules=MODS) for v in vars_]
    hess = {}
    for a in range(len(vars_)):
        for b in range(a, len(vars_)):
            d2 = sp.diff(expr, vars_[a], vars_[b])
            if d2 != 0:
                hess[(a, b)] = sp.lambdify(args, d2, modules=MODS)
    names = ['%d:%s' % (i, c) for i in sqs for c in 'xyt']
    ROWS[rid] = (fval, grads, hess, names, aL, sqs)
    return ROWS[rid]


def const_vals(sqs):
    out = []
    for i in sqs:
        out += list(SQ[i])
    return out + [UU]


def row_at(rid, p0):
    """value (interval) and gradient {vidx: interval} at z0 = (pose p0, fibre 0); p0: {var name: Fraction}"""
    fval, grads, hess, names, aL, sqs = row_funcs(rid)
    vv = [IV(p0.get(nm, 0)) if nm.endswith(':t') else iv.mpf(0) for nm in names]
    args = vv + const_vals(sqs)
    val = asiv(fval(*args))
    g = {VI[nm]: asiv(grads[a](*args)) for a, nm in enumerate(names)}
    return val, aL, g


HB = {}
HINF = Fraction(21, 20)      # Hessian reserve of Def. 3.1; --hinf overrides (any value >= 1 is a valid weight)


def hess_bounds(rid, r):
    """{(ia, ib): Fraction} inflated weights (diag: positive part upper bound, offdiag: |.| bound) over B(r)"""
    key = (rid, r)
    if key in HB:
        return HB[key]
    fval, grads, hess, names, aL, sqs = row_funcs(rid)
    vv = [ivbox(r) for nm in names]
    args = vv + const_vals(sqs)
    out = {}
    for (a, b), fh in hess.items():
        h = asiv(fh(*args))
        ia, ib = VI[names[a]], VI[names[b]]
        k2 = (min(ia, ib), max(ia, ib))
        if ia == ib:
            v = max(fr_hi(h.b), Fraction(0))
        else:
            v = fr_hi(max(abs(h.a), abs(h.b)))
        v = v * HINF
        if v != 0:
            out[k2] = max(out.get(k2, Fraction(0)), v)
    HB[key] = out
    return out


# ----------------------------------------------------------------------------- systems.json (own validation)
def load_systems():
    S = json.load(open(SYSPATH))
    assert S['var'] == VARS, 'variable order'
    syst = S['systems']
    assert len(syst) == 128
    own = {'cls': {tuple(sorted(b)) for b in BRANCHES}}
    for a in ALT:
        own[a] = {tuple(sorted([r for r in b if r not in TIGHT3] + ALT[a])) for b in BRANCHES}
    seen = {k: set() for k in own}
    for si, s in enumerate(syst):
        assert s['si'] == si
        kind = 'cls' if s['kind'] == 'cls' else s['alt']
        assert kind in own, 'kind'
        assert len(s['aligned']) == len(s['members']) >= 1
        m = len(s['aligned'][0])
        for al in s['aligned']:
            assert len(al) == m and len(set(al)) == m
            k = tuple(sorted(al))
            assert k in own[kind], 'member row set not an own branch'
            assert k not in seen[kind], 'branch twice'
            seen[kind].add(k)
    for k in own:
        assert len(seen[k]) == 128, 'not all branches covered for ' + k
    return syst


def chart_at_e1():
    """all 63 chart rows vanish at E1 (own inventory-type check); the alternative rows: exactly one negative each"""
    p0 = {}
    worst = Fraction(0)
    allrows = sorted({r for b in BRANCHES for r in b})
    assert len(allrows) == 63
    for rid in allrows:
        val, aL, g = row_at(rid, p0)
        w = max(abs(fr_lo(val.a)), abs(fr_hi(val.b)))
        worst = max(worst, w)
    altneg = {}
    for a, rows in ALT.items():
        vals = [row_at(r, p0)[0] for r in rows]
        altneg[a] = [k for k, v in enumerate(vals) if v.b < 0]
        assert all(v.a > 0 or v.b < 0 for v in vals), 'alternative row value contains 0 at E1'
    return float(worst), altneg


# ----------------------------------------------------------------------------- boxes and tiling (own)
def box_of(path, D, HC):
    parts = path.split('/')
    t = int(parts[0])
    assert 0 <= t <= 80 and parts[0] == str(t)
    cuts = [(-D, -HC), (-HC, HC), (HC, D)]
    lo, hi = [], []
    for i in range(4):
        d = (t // 3 ** i) % 3
        lo.append(cuts[d][0]); hi.append(cuts[d][1])
    for s in parts[1:]:
        assert len(s) == 2 and s[0] in '0123' and s[1] in '+-'
        d = int(s[0])
        mid = (lo[d] + hi[d]) / 2
        if s[1] == '-':
            hi[d] = mid
        else:
            lo[d] = mid
    return lo, hi


def tiling(boxes, D, HC, with_central):
    for lo, hi in boxes:
        assert all(-D <= a < b <= D for a, b in zip(lo, hi)), 'box outside domain'
    vol = sum((np.prod([Fraction(b - a) for a, b in zip(lo, hi)]) for lo, hi in boxes), Fraction(0))
    ref = (2 * D) ** 4 - (Fraction(0) if with_central else (2 * HC) ** 4)
    assert vol == ref, 'volume %s != %s' % (vol, ref)
    allb = list(boxes) + ([] if with_central else [([-HC] * 4, [HC] * 4)])
    for i in range(len(allb)):
        for j in range(i + 1, len(allb)):
            li, hi_ = allb[i]; lj, hj = allb[j]
            assert not all(li[d] < hj[d] and lj[d] < hi_[d] for d in range(4)), 'overlap %d %d' % (i, j)
    return len(boxes)


# ----------------------------------------------------------------------------- replay (exact Fractions)
def node_data(p0, syst, DL, D, r):
    """per system: gamma (Fractions, incl. aL*DL), Glo/Ghi per position {k: Fraction}, weights per position"""
    cache = {}

    def enc(rid):
        if rid not in cache:
            val, aL, g = row_at(rid, p0)
            cache[rid] = (fr_hi(val.b), aL, {k: (fr_lo(x.a), fr_hi(x.b)) for k, x in g.items()})
        return cache[rid]
    out = []
    for s in syst:
        m = len(s['aligned'][0])
        gam, Glo, Ghi, W = [], [], [], []
        for p in range(m):
            rows = sorted({al[p] for al in s['aligned']})
            es = [enc(rd) for rd in rows]
            aLs = {e[1] for e in es}
            assert len(aLs) == 1, 'side coefficient differs within a position'
            aL = aLs.pop()
            gam.append(max(e[0] for e in es) + (DL if aL == 1 else 0))
            lo_, hi_ = {}, {}
            keys = set()
            for e in es:
                keys |= set(e[2])
            for k in keys:
                lo_[k] = min(e[2].get(k, (Fraction(0), Fraction(0)))[0] for e in es)
                hi_[k] = max(e[2].get(k, (Fraction(0), Fraction(0)))[1] for e in es)
            H = {}
            for rd in rows:
                for kk, v in hess_bounds(rd, r).items():
                    H[kk] = max(H.get(kk, Fraction(0)), v)
            Glo.append(lo_); Ghi.append(hi_); W.append(H)
        out.append((gam, Glo, Ghi, W))
    return out


LDEN = Fraction(1, 1 << 48)
BDEN = 1 << 40


def ceil_grid(x):
    return Fraction(-((-x.numerator * BDEN) // x.denominator), BDEN)


def replay(recs, idx, num, data, beta0, D):
    gam, Glo, Ghi, W = data
    m = len(gam)
    sweeps, closure = {}, None
    for kind, sw, j, s, off, nnz in recs:
        ii = [int(v) for v in idx[off:off + nnz]]
        nn = [int(v) for v in num[off:off + nnz]]
        assert nnz >= 1 and max(ii) < m and min(nn) >= 0 and len(set(ii)) == nnz, 'bad multiplier'
        lam = [(i, Fraction(n_) * LDEN) for i, n_ in zip(ii, nn)]
        if kind == 0:
            assert j in FIB and s in (1, -1), 'bad target'
            assert (j, s) not in sweeps.setdefault(sw, {}), 'duplicate target'
            sweeps[sw][(j, s)] = lam
        else:
            assert kind == 1 and closure is None
            closure = (sw, lam)
    nsw = len(sweeps)
    assert sorted(sweeps) == list(range(nsw)) and (closure is None or closure[0] == nsw), 'step order'
    beta = list(beta0)
    nl = 0

    def qvals(beta):
        out = []
        for H in W:
            q = Fraction(0)
            for (a, b), v in H.items():
                q += v * beta[a] * beta[a] if a == b else 2 * v * beta[a] * beta[b]
            out.append(q)
        return out

    def phi(lam, jS, beta, q):
        S1 = sum((lv * gam[p] for p, lv in lam), Fraction(0))
        elo, ehi = {}, {}
        for p, lv in lam:
            for k, v in Glo[p].items():
                elo[k] = elo.get(k, Fraction(0)) + lv * v
                ehi[k] = ehi.get(k, Fraction(0)) + lv * Ghi[p][k]
        if jS is not None:
            j, s = jS
            elo[j] = elo.get(j, Fraction(0)) + s
            ehi[j] = ehi.get(j, Fraction(0)) + s
        S2 = sum((max(abs(elo[k]), abs(ehi[k])) * beta[k] for k in elo), Fraction(0))
        S3 = sum((lv * q[p] for p, lv in lam), Fraction(0))
        return S1, S2, S3

    for sw in range(nsw):
        q = qvals(beta)
        new = list(beta)
        byj = {}
        for (j, s), lam in sweeps[sw].items():
            byj.setdefault(j, {})[s] = lam
        for j, d in byj.items():
            assert set(d) == {1, -1}, 'both signs needed'
            bmax = None
            for s in (1, -1):
                nl += 1
                S1, S2, S3 = phi(d[s], (j, s), beta, q)
                b = S1 / D + S2 + D / 2 * S3
                bmax = b if bmax is None else max(bmax, b)
            if bmax < 0:
                return True, beta, nl, -bmax
            bn = ceil_grid(bmax)
            if bn < new[j]:
                new[j] = bn
        beta = new
    if closure is not None:
        nl += 1
        q = qvals(beta)
        S1, S2, S3 = phi(closure[1], None, beta, q)
        v = S1 + D * S2 + D * D / 2 * S3
        if v < 0:
            return True, beta, nl, -v
    return False, beta, nl, None


# ----------------------------------------------------------------------------- driver
def main():
    args = sys.argv[1:]
    assert args[0] == 'job'
    rdir, mode, DL = args[1], args[2], Fraction(args[3])
    dk = Fraction(args[4]) if mode == 'level' else None
    profile = 'D03'
    if '--profile' in args:
        profile = args[args.index('--profile') + 1]
    D = {'D03': Fraction(3, 100), 'D05': Fraction(1, 20)}[profile]
    r = D
    HC = Fraction(9, 1000)
    out = args[args.index('--out') + 1] if '--out' in args else None
    sel_paths = args[args.index('--leaves') + 1].split(',') if '--leaves' in args else []
    nrand = int(args[args.index('--random') + 1]) if '--random' in args else 0
    seed = int(args[args.index('--seed') + 1]) if '--seed' in args else 1
    ntight = int(args[args.index('--tight') + 1]) if '--tight' in args else 0
    target = Fraction(args[args.index('--target') + 1]) if '--target' in args else None
    forceDL = '--force-DL' in args        # negative control: replay at a DL other than the recorded one
    global HINF
    if '--hinf' in args:
        HINF = Fraction(args[args.index('--hinf') + 1]); assert HINF >= 1
        HB.clear()
    t0 = time.process_time()
    syst = load_systems()
    worst_e1, altneg = chart_at_e1()
    log('E1 check: max |row| at E1 = %.3e; negative alternative rows at E1: %s' % (worst_e1, altneg))
    assert worst_e1 < 1e-35 and all(len(v) == 1 for v in altneg.values())   # 2^-120 grid = 7.5e-37
    res = dict(checker='rv-semi-e1 own spot (sympy/mpmath.iv/Fraction)', hinf=str(HINF), run=rdir, mode=mode, DL=str(DL),
               delta_k=str(dk) if dk is not None else None, profile=profile, e1_row_max=worst_e1,
               alt_negative_at_e1={k: v for k, v in altneg.items()})
    if mode == 'central':
        meta = json.load(open(rdir + '.json'))
        z = np.load(rdir + '.npz')
        assert Fraction(meta['hinf']) == Fraction(21, 20) and Fraction(meta['D']) == D and meta['lgrid_log2'] == 48 \
            and meta['bgrid_log2'] == 40, 'header'
        lf = meta['leaves'][0]
        assert len(meta['leaves']) == 1 and lf['path'] == 'C' and Fraction(lf['DL']) == DL
        lo, hi = [Fraction(x) for x in lf['lo']], [Fraction(x) for x in lf['hi']]
        assert lo == [-HC] * 4 and hi == [HC] * 4
        beta0 = [Fraction(1)] * 39
        for k in PID:
            beta0[k] = HC / D
        data = node_data({}, syst, DL, D, r)
        rec = z['rec']
        fails, worst, nl = [], Fraction(0), 0
        for si in range(128):
            rs = rec[rec[:, 1] == si]
            recs = [tuple(int(v) for v in rw[2:8]) for rw in rs]
            closed, beta, n_, mg = replay(recs, z['idx'], z['num'], data[si], beta0, D)
            nl += n_
            if syst[si]['kind'] == 'alt':
                if not closed:
                    fails.append((si, 'alt not closed'))
            else:
                if closed:
                    fails.append((si, 'cls closed but E1 feasible')); continue
                fb = max(beta[k] for k in FIB) * D
                worst = max(worst, fb)
                if target is not None and fb > target:
                    fails.append((si, 'fibre bound %s' % float(fb)))
        res.update(systems=128, lambdas=nl, worst_fibre_bound=str(worst), worst_float=float(worst), fails=fails,
                   ok=not fails)
    else:
        bases = sorted(os.path.join(rdir, f[:-5]) for f in os.listdir(rdir) if f.startswith('shard_') and f.endswith('.json'))
        leaves = []
        for base in bases:
            meta = json.load(open(base + '.json'))
            assert Fraction(meta['hinf']) == Fraction(21, 20) and Fraction(meta['D']) == D and meta['lgrid_log2'] == 48 \
                and meta['bgrid_log2'] == 40, 'header'
            for li, lf in enumerate(meta['leaves']):
                leaves.append((base, li, lf))
        # own tiling of ALL leaves
        boxes = []
        for base, li, lf in leaves:
            lo, hi = box_of(lf['path'], D, HC)
            assert [str(x) for x in lo] == lf['lo'] and [str(x) for x in hi] == lf['hi'], 'stored box != path box'
            assert forceDL or Fraction(lf['DL']) == DL, 'DL'
            if mode == 'leaves':
                assert lf['path'].split('/')[0] != '40'
            boxes.append((lo, hi))
        ntile = tiling(boxes, D, HC, with_central=(mode == 'level'))
        log('tiling ok: %d leaves' % ntile)
        # selection: explicit + random + tightest (closed: producer value closest to 0; inner: fibre bound closest to dk)
        paths = [lf['path'] for _, _, lf in leaves]
        chosen = list(sel_paths)
        rng = random.Random(seed)
        chosen += rng.sample(paths, min(nrand, len(paths)))
        if ntight:
            score = []
            for _, _, lf in leaves:
                vals = [v['value'] for v in lf['systems'].values()]
                neg = [v for v in vals if v < 0]
                sc = max(neg) if neg else -1.0
                score.append((sc, lf['path']))
            score.sort(reverse=True)
            chosen += [p for _, p in score[:ntight]]
            if dk is not None:
                jl = [json.loads(l) for l in open(os.path.join(rdir, 'journal.jsonl'))]
                inn = sorted([(j['max_fibre_bound'], j['path']) for j in jl if j.get('inner_systems', 0) > 0], reverse=True)
                chosen += [p for _, p in inn[:ntight]]
        if '--all' in args:
            chosen = list(paths)
        chosen = list(dict.fromkeys(chosen))
        log('checking %d leaves: %s' % (len(chosen), chosen))
        results = []
        fails = []
        nsys = nl = ninner = 0
        zcache = {}
        for base, li, lf in leaves:
            if lf['path'] not in chosen:
                continue
            if base not in zcache:
                zcache[base] = np.load(base + '.npz')
            z = zcache[base]
            lo, hi = box_of(lf['path'], D, HC)
            p0 = {POSE[i]: (lo[i] + hi[i]) / 2 for i in range(4)}
            beta0 = [Fraction(1)] * 39
            for i, k in enumerate(PID):
                beta0[k] = (hi[i] - lo[i]) / 2 / D
            data = node_data(p0, syst, DL, D, r)
            rec = z['rec']
            sel = rec[rec[:, 0] == li]
            lres = dict(path=lf['path'], closed=0, inner=0, fails=[], tight_closure=None, max_fibre=None)
            isin = dk is not None and all(max(abs(a), abs(b)) < dk for a, b in zip(lo, hi))
            for si in range(128):
                rs = sel[sel[:, 1] == si]
                recs = [tuple(int(v) for v in rw[2:8]) for rw in rs]
                if not recs:
                    lres['fails'].append((si, 'missing')); continue
                closed, beta, n_, mg = replay(recs, z['idx'], z['num'], data[si], beta0, D)
                nsys += 1; nl += n_
                if closed:
                    lres['closed'] += 1
                    lres['min_margin'] = min(lres.get('min_margin') or 1.0, float(mg))
                    continue
                if isin:
                    fb = max(beta[k] for k in FIB) * D
                    lres['max_fibre'] = max(lres['max_fibre'] or 0, float(fb))
                    if fb < dk:
                        lres['inner'] += 1; ninner += 1
                        continue
                lres['fails'].append((si, 'not closed'))
            if lres['fails']:
                fails.append((lf['path'], lres['fails'][:3]))
            results.append(lres)
            log('  leaf %s: closed %d inner %d fails %d cpu %.0fs' % (lf['path'], lres['closed'], lres['inner'],
                                                                     len(lres['fails']), time.process_time() - t0))
        res.update(leaves_total=len(leaves), tiling=ntile, leaves_checked=len(results), systems=nsys, lambdas=nl,
                   inner_systems=ninner, per_leaf=results, fails=fails, ok=(not fails) and len(results) == len(chosen))
    res['cpu_s'] = round(time.process_time() - t0, 1)
    if out:
        json.dump(res, open(out, 'w'), indent=1)
    log('SPOT', json.dumps({k: v for k, v in res.items() if k not in ('per_leaf', 'fails')}), 'fails:', res['fails'][:5])
    sys.exit(0 if res['ok'] else 1)


if __name__ == '__main__':
    main()
