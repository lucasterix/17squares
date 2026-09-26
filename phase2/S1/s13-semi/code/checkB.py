"""p2-s13-semi CHECKER B (exact; pure Python integers and Fractions; independent of the producer and of checkA).

Independent parts (no python-flint, no mpmath, no kfield/chart/common import):
  * own E1 loader: e1_exact.json (P_t, isolating interval of t0, K-coordinates of the squares); t0 enclosure checked
    by an exact sign change of P_t and a sign-definite interval enclosure of P_t' on the interval (unique root);
  * own interval arithmetic on dyadic integers (scale 2^-PREC, outward rounding), own cos/sin enclosures
    (Taylor series with remainder), U = (t+1)(t+5)/(1+2t-t^2) on the t0 interval;
  * rows in VERTEX form evaluated by first-order forward automatic differentiation (values/gradients at z0) and
    Hessian enclosures over B(3/100) by second-order forward automatic differentiation (no closed-form Hessians);
  * own hard-coded chart B' row list (35 fixed rows, 6 multi-line pairs), own branch enumeration;
  * replay in exact integer arithmetic; tiling by containment + pairwise disjoint interiors + exact volume.
HARD-CODED: P13 pose; D = 3/100; cuts +-9/1000; HINF = 21/20; Hessian box B(3/100); grids 2^-48 (lambda), 2^-40 (beta);
TIGHT3 / ALT rows (s12b T2 relaxation).
Usage:
  checkB.py leaves <run dir> <DL fraction>                       (fixed-side annulus run: central box excluded)
  checkB.py level <run dir> <G fraction> <delta_k fraction>      (growth level: all 81 level-1 boxes)
  checkB.py central <shard base> <DL fraction> <fibre target>
Exit 0 iff everything verifies.
"""
import os, sys, json, time, itertools
from fractions import Fraction
import numpy as np            # only for reading the .npz certificate arrays

HERE = os.path.dirname(os.path.abspath(__file__))
E1PATH = os.path.join(HERE, "e1_exact.json")
PREC = 128
SC = 1 << PREC
D = Fraction(3, 100)
HC = Fraction(9, 1000)
HINF = Fraction(21, 20)
RH = Fraction(3, 100)
LDEN = 1 << 48
BDEN = 1 << 40
# hard-coded domain profiles (the certificate header must match the selected profile); default D03 = SEMI-E1
PROFILES = {"D03": (Fraction(3, 100), Fraction(3, 100)), "D05": (Fraction(1, 20), Fraction(1, 20))}
if "--profile" in sys.argv:
    _i = sys.argv.index("--profile"); PROFILE = sys.argv[_i + 1]; del sys.argv[_i:_i + 2]
else:
    PROFILE = "D03"
D, RH = PROFILES[PROFILE]

CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
VARS = ["%d:%s" % (i, c) for i in CORE for c in "xyt"]
VI = {v: k for k, v in enumerate(VARS)}
POSEV = ["0:t", "3:t", "8:t", "7:t"]
PIDX = [VI[v] for v in POSEV]
FIBRE = [k for k in range(39) if k not in PIDX]

FIXED = ['wall:1:0:y<=L', 'wall:1:1:x>=0', 'wall:1:1:y<=L', 'wall:1:2:x>=0', 'wall:5:3:x<=L', 'wall:6:1:x>=0',
         'wall:6:2:x>=0', 'wall:10:0:y<=L', 'wall:10:1:y<=L', 'wall:11:0:x<=L', 'wall:11:2:y>=0', 'wall:11:3:y>=0',
         'wall:11:3:x<=L', 'wall:12:2:y>=0', 'wall:12:3:y>=0', 'wall:14:0:x<=L', 'wall:14:0:y<=L', 'wall:14:1:y<=L',
         'wall:14:3:x<=L', 'wall:15:1:x>=0', 'wall:15:2:x>=0', 'wall:16:0:x<=L', 'wall:16:3:x<=L', 'strut:8:3:16:1',
         'strut:3:3:12:1', 'shelfmid:6', 'pair:0:1:10:3', 'pair:0:0:14:2', 'pair:7:1:1:3', 'pair:3:2:6:0',
         'pair:3:1:15:3', 'pair:16:1:5:2', 'pair:8:1:7:3', 'pair:7:0:10:2', 'pair:7:2:15:0']
MULTI = [[['pair:0:3:5:0', 'pair:0:3:5:1'], ['pair:5:1:0:2', 'pair:5:1:0:3']],
         [['pair:0:2:8:0', 'pair:0:2:8:3'], ['pair:8:0:0:1', 'pair:8:0:0:2']],
         [['pair:3:0:8:1', 'pair:3:0:8:2'], ['pair:8:2:3:0', 'pair:8:2:3:3']],
         [['pair:11:2:12:0', 'pair:11:2:12:3'], ['pair:12:0:11:1', 'pair:12:0:11:2']],
         [['pair:11:1:16:2', 'pair:11:1:16:3'], ['pair:16:3:11:0', 'pair:16:3:11:1']],
         [['pair:12:0:16:1', 'pair:12:0:16:2'], ['pair:12:1:16:2', 'pair:12:1:16:3'],
          ['pair:16:2:12:0', 'pair:16:2:12:3'], ['pair:16:3:12:0', 'pair:16:3:12:1']]]
TIGHT3 = ["pair:3:2:6:0", "pair:3:1:15:3", "pair:8:1:7:3"]
ALTROWS = {"6:0:3": ["pair:6:0:3:%d" % k for k in range(4)], "15:0:3": ["pair:15:0:3:%d" % k for k in range(4)],
           "7:3:8": ["pair:7:3:8:%d" % k for k in range(4)]}
BRANCHES = []
for sel in itertools.product(*[range(len(o)) for o in MULTI]):
    rows = list(FIXED)
    for o, s in zip(MULTI, sel):
        rows += o[s]
    BRANCHES.append(rows)
assert len(BRANCHES) == 128


# ---------------- dyadic interval arithmetic ----------------
def fdn(f):
    f = Fraction(f)
    return (f.numerator * SC) // f.denominator


def fup(f):
    f = Fraction(f)
    return -((-f.numerator * SC) // f.denominator)


class I:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi):
        assert lo <= hi
        self.lo, self.hi = lo, hi

    @staticmethod
    def c(f):
        return I(fdn(f), fup(f))

    @staticmethod
    def pm(r):          # [-r, r]
        return I(-fup(r), fup(r))

    def __add__(s, o):
        if not isinstance(o, I):
            o = I.c(o)
        return I(s.lo + o.lo, s.hi + o.hi)
    __radd__ = __add__

    def __neg__(s):
        return I(-s.hi, -s.lo)

    def __sub__(s, o):
        if not isinstance(o, I):
            o = I.c(o)
        return I(s.lo - o.hi, s.hi - o.lo)

    def __rsub__(s, o):
        return (-s) + o

    def __mul__(s, o):
        if not isinstance(o, I):
            o = I.c(o)
        p = (s.lo * o.lo, s.lo * o.hi, s.hi * o.lo, s.hi * o.hi)
        return I(min(p) >> PREC, -((-max(p)) >> PREC))
    __rmul__ = __mul__

    def hull(s, o):
        return I(min(s.lo, o.lo), max(s.hi, o.hi))

    def upF(s):
        return Fraction(s.hi, SC)

    def absupF(s):
        return Fraction(max(abs(s.lo), abs(s.hi)), SC)

    def w(s):
        return (s.hi - s.lo) / SC


def poly_eval_frac(coef_asc, t):
    r = Fraction(0)
    for c in reversed(coef_asc):
        r = r * t + c
    return r


def poly_interval(coef_asc, a, b):
    """exact rational interval enclosure of a polynomial on [a, b] (interval Horner, 0 < a < b)"""
    lo = hi = Fraction(0)
    for c in reversed(coef_asc):
        p = (lo * a, lo * b, hi * a, hi * b)
        lo, hi = min(p) + c, max(p) + c
    return lo, hi


# ---------------- E1 ----------------
E1J = json.load(open(E1PATH))
PT = [Fraction(c) for c in reversed(E1J["P_t_desc"])]
TA, TB = (Fraction(x) for x in E1J["t0_isolating_interval"])
assert Fraction(3, 8) < TA < TB <= Fraction(1, 2)
assert poly_eval_frac(PT, TA) * poly_eval_frac(PT, TB) < 0, "no sign change of P_t on the t0 interval"
DPT = [k * PT[k] for k in range(1, len(PT))]
_dlo, _dhi = poly_interval(DPT, TA, TB)
assert _dlo > 0 or _dhi < 0, "P_t' not sign-definite on the t0 interval"


def kval(coefs):
    lo, hi = poly_interval([Fraction(c) for c in coefs], TA, TB)
    return I(fdn(lo), fup(hi))


SQ = {}
for s in E1J["squares"]:
    SQ[s["i"]] = tuple(kval(s[k]) for k in ("x", "y", "cos", "sin"))
for i in CORE:
    x, y, c, s = SQ[i]
    one = c * c + s * s
    assert one.lo <= SC + (SC >> 100) and one.hi >= SC - (SC >> 100), "cos^2 + sin^2 != 1"
_t = I(fdn(TA), fup(TB))
_num = (_t + 1) * (_t + 5)
_den = 1 + 2 * _t - _t * _t
assert _den.lo > 0
UINT = I((_num.lo * SC) // _den.hi if _num.lo >= 0 else None, -((-_num.hi * SC) // _den.lo))
_ua, _ub = (Fraction(x) for x in E1J["U_isolating_interval"])
assert UINT.lo <= fup(_ub) and UINT.hi >= fdn(_ua), "U enclosure inconsistent with U_isolating_interval"
UINT = I(max(UINT.lo, fdn(_ua)), min(UINT.hi, fup(_ub)))


def cos_sin_frac(phi):
    """enclosures of cos(phi), sin(phi) for a rational |phi| <= 1/10 (Taylor with alternating-series remainder)"""
    phi = Fraction(phi)
    assert abs(phi) <= Fraction(1, 10)
    c = s = Fraction(0)
    term = Fraction(1)
    n = 16
    for k in range(2 * n + 2):
        if k > 0:
            term = term * phi / k
        if k % 2 == 0:
            c += term if (k // 2) % 2 == 0 else -term
        else:
            s += term if (k // 2) % 2 == 0 else -term
    rem = abs(phi) ** (2 * n + 2) / Fraction(1)  # crude: |phi|^m/m! <= |phi|^m
    return I(fdn(c - rem), fup(c + rem)), I(fdn(s - rem), fup(s + rem))


# ---------------- forward AD (1st and 2nd order) over intervals ----------------
class AD:
    """value, gradient {var: I}, Hessian {(a, b): I} (a <= b) -- second order optional"""
    __slots__ = ("v", "g", "h")

    def __init__(self, v, g=None, h=None):
        self.v, self.g, self.h = v, (g or {}), h

    def __add__(s, o):
        if not isinstance(o, AD):
            return AD(s.v + o, dict(s.g), None if s.h is None else dict(s.h))
        g = dict(s.g)
        for k, x in o.g.items():
            g[k] = g[k] + x if k in g else x
        h = None
        if s.h is not None:
            h = dict(s.h)
            for k, x in o.h.items():
                h[k] = h[k] + x if k in h else x
        return AD(s.v + o.v, g, h)
    __radd__ = __add__

    def __neg__(s):
        return AD(-s.v, {k: -x for k, x in s.g.items()}, None if s.h is None else {k: -x for k, x in s.h.items()})

    def __sub__(s, o):
        return s + (-o)

    def __rsub__(s, o):
        return (-s) + o

    def scale(s, f):
        return AD(s.v * f, {k: x * f for k, x in s.g.items()}, None if s.h is None else {k: x * f for k, x in s.h.items()})

    def __mul__(s, o):
        if not isinstance(o, AD):
            return s.scale(o)
        g = {}
        for k, x in s.g.items():
            g[k] = x * o.v
        for k, x in o.g.items():
            g[k] = g[k] + s.v * x if k in g else s.v * x
        h = None
        if s.h is not None:
            h = {}
            for k, x in s.h.items():
                h[k] = x * o.v
            for k, x in o.h.items():
                h[k] = h[k] + s.v * x if k in h else s.v * x
            for a, xa in s.g.items():
                for b, yb in o.g.items():
                    key = (a, b) if VI[a] <= VI[b] else (b, a)
                    t = xa * yb
                    if a == b:
                        t = t * 2
                        h[key] = h[key] + t if key in h else t
                    else:
                        h[key] = h[key] + t if key in h else t
        return AD(s.v * o.v, g, h)
    __rmul__ = __mul__


def pose_ad(i, phi=None, box=None, second=False):
    """AD objects (x, y, c, s) of core square i.  point mode: fibre 0, angle deviation phi (Fraction) ; box mode:
    B(box) around E1 (interval values)."""
    x, y, c, s = SQ[i]
    if box is not None:
        r = box
        cr = I(fdn(1 - r * r / 2), fup(1))
        sr = I.pm(r)
        C_, S_ = c * cr - s * sr, s * cr + c * sr
        X, Y = x + I.pm(r), y + I.pm(r)
    else:
        if phi is not None and phi != 0:
            cp, sp = cos_sin_frac(phi)
            C_, S_ = c * cp - s * sp, s * cp + c * sp
        else:
            C_, S_ = c, s
        X, Y = x, y
    tv, xv, yv = "%d:t" % i, "%d:x" % i, "%d:y" % i
    one = I.c(1)
    if second:
        return (AD(X, {xv: one}, {}), AD(Y, {yv: one}, {}),
                AD(C_, {tv: -S_}, {(tv, tv): -C_}), AD(S_, {tv: C_}, {(tv, tv): -S_}))
    return AD(X, {xv: one}), AD(Y, {yv: one}), AD(C_, {tv: -S_}), AD(S_, {tv: C_})


EPS = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
HALF = Fraction(1, 2)


def row_ad(rid, poses):
    """vertex-form row (side U), returns (AD, aL)"""
    f = rid.split(":")
    if f[0] == "wall":
        i, k, w = int(f[1]), int(f[2]), f[3]
        x, y, c, s = poses[i]
        e1, e2 = EPS[k]
        px = x + (c * (e1 * HALF) - s * (e2 * HALF))
        py = y + (s * (e1 * HALF) + c * (e2 * HALF))
        if w == "x>=0":
            return px, 0
        if w == "y>=0":
            return py, 0
        if w == "x<=L":
            return (-px) + UINT, 1
        if w == "y<=L":
            return (-py) + UINT, 1
    if f[0] in ("pair", "strut"):
        o, m, q, k = int(f[1]), int(f[2]), int(f[3]), int(f[4])
        xo, yo, co, so = poses[o]
        xq, yq, cq, sq = poses[q]
        n = [(co, so), (-so, co), (-co, -so), (so, -co)][m]
        e1, e2 = EPS[k]
        px = xq + (cq * (e1 * HALF) - sq * (e2 * HALF))
        py = yq + (sq * (e1 * HALF) + cq * (e2 * HALF))
        off = HALF if f[0] == "pair" else Fraction(3, 2)
        return n[0] * (px - xo) + n[1] * (py - yo) - off, 0
    if rid == "shelfmid:6":
        x, y, c, s = poses[6]
        return y - c * HALF - 1, 0     # y-coordinate of the midpoint a_6 - v_6/2 of edge 3, minus 1
    raise ValueError(rid)


def hessian_bounds(rid):
    poses = {i: pose_ad(i, box=RH, second=True) for i in CORE}
    r, _ = row_ad(rid, poses)
    out = {}
    for (a, b), x in r.h.items():
        ia, ib = VI[a], VI[b]
        if ia == ib:
            v = max(Fraction(x.hi, SC), Fraction(0))
        else:
            v = x.absupF()
        if v != 0:
            out[(ia, ib) if ia <= ib else (ib, ia)] = HINF * v
    return out


HCACHE = {}


def hb(rid):
    if rid not in HCACHE:
        HCACHE[rid] = hessian_bounds(rid)
    return HCACHE[rid]


# ---------------- systems ----------------
def load_systems():
    S = json.load(open(os.path.join(HERE, "..", "data", "systems.json")))
    syst = S["systems"]
    assert len(syst) == 128
    cover = {None: [], "6:0:3": [], "15:0:3": [], "7:3:8": []}
    for si, s in enumerate(syst):
        alt = s["alt"] if s["kind"] == "alt" else None
        assert (s["kind"] == "cls" and alt is None) or (s["kind"] == "alt" and alt in ALTROWS)
        cover[alt] += s["members"]
        for b, al in zip(s["members"], s["aligned"]):
            own = list(BRANCHES[b]) if alt is None else [r for r in BRANCHES[b] if r not in TIGHT3] + ALTROWS[alt]
            assert sorted(al) == sorted(own) and len(al) == len(s["aligned"][0]), "system rows"
        assert len(s["members"]) == len(s["aligned"]) >= 1
    for k, v in cover.items():
        assert sorted(v) == list(range(128)), "partition"
    return syst


def box_of(path):
    parts = path.split("/")
    t = int(parts[0])
    assert 0 <= t <= 80 and parts[0] == str(t)
    cuts = [(-D, -HC), (-HC, HC), (HC, D)]
    lo = [cuts[(t // 3 ** i) % 3][0] for i in range(4)]
    hi = [cuts[(t // 3 ** i) % 3][1] for i in range(4)]
    for s in parts[1:]:
        assert len(s) == 2 and s[0] in "0123" and s[1] in "+-"
        d = int(s[0])
        m = (lo[d] + hi[d]) / 2
        if s[1] == "-":
            hi[d] = m
        else:
            lo[d] = m
    return lo, hi


def tiling(boxes, with_central):
    for lo, hi in boxes:
        assert all(-D <= a < b <= D for a, b in zip(lo, hi)), "box outside the domain"
    vol = Fraction(0)
    for lo, hi in boxes:
        v = Fraction(1)
        for a, b in zip(lo, hi):
            v *= b - a
        vol += v
    ref = (2 * D) ** 4 - (0 if with_central else (2 * HC) ** 4)
    assert vol == ref, "volume"
    allb = list(boxes) + ([] if with_central else [([-HC] * 4, [HC] * 4)])
    n = len(allb)
    for i in range(n):
        li, hi_ = allb[i]
        for j in range(i + 1, n):
            lj, hj = allb[j]
            if all(li[d] < hj[d] and lj[d] < hi_[d] for d in range(4)):
                raise AssertionError("overlapping interiors")
    return len(boxes)


# ---------------- replay (exact integers) ----------------
def prepare(p0, syst, DL):
    poses = {i: pose_ad(i, phi=(p0[POSEV.index("%d:t" % i)] if "%d:t" % i in POSEV else None)) for i in CORE}
    cache = {}

    def enc(rid):
        if rid not in cache:
            r, aL = row_ad(rid, poses)
            cache[rid] = (r.v, aL, {VI[k]: x for k, x in r.g.items()})
        return cache[rid]
    dlu = fup(DL)
    out = []
    for s in syst:
        m = len(s["aligned"][0])
        g0hi, Glo, Ghi, Hs = [], [], [], []
        for p in range(m):
            rows = sorted({al[p] for al in s["aligned"]})
            es = [enc(r) for r in rows]
            aLs = {e[1] for e in es}
            assert len(aLs) == 1
            v = es[0][0]
            for e in es[1:]:
                v = v.hull(e[0])
            ks = set()
            for e in es:
                ks |= set(e[2])
            lo_, hi_ = {}, {}
            for k in ks:
                x = None
                for e in es:
                    y = e[2].get(k, I(0, 0))
                    x = y if x is None else x.hull(y)
                lo_[k], hi_[k] = x.lo, x.hi
            H = {}
            for r in rows:
                for key, val in hb(r).items():
                    if val > H.get(key, Fraction(-1)):
                        H[key] = val
            g0hi.append(v.hi + (dlu if aLs.pop() == 1 else 0))
            Glo.append(lo_); Ghi.append(hi_); Hs.append(H)
        out.append((g0hi, Glo, Ghi, Hs))
    return out


def qup(Hs, beta):
    """q_p(beta) upper bounds as ints scaled 2^100 (beta: ints scaled 2^40)"""
    out = []
    for H in Hs:
        q = Fraction(0)
        for (a, b), v in H.items():
            q += v * beta[a] * beta[a] if a == b else 2 * v * beta[a] * beta[b]
        q = q / (BDEN * BDEN)
        out.append(-((-q.numerator << 100) // q.denominator))
    return out


def replay(recs, idx, num, data, beta0):
    g0hi, Glo, Ghi, Hs = data
    m = len(g0hi)
    beta = list(beta0)                         # ints, scale 2^40
    sweeps, closure = {}, None
    for kind, sw, j, s, off, nnz in recs:
        ii = [int(x) for x in idx[off:off + nnz]]
        nn = [int(x) for x in num[off:off + nnz]]
        if nnz < 1 or max(ii) >= m or min(nn) < 0 or len(set(ii)) != nnz:
            raise AssertionError("bad lambda")
        lam = list(zip(ii, nn))
        if kind == 0:
            if j not in FIBRE or s not in (1, -1):
                raise AssertionError("bad target")
            dd = sweeps.setdefault(sw, {})
            if (j, s) in dd:
                raise AssertionError("duplicate target")
            dd[(j, s)] = lam
        elif kind == 1 and closure is None:
            closure = (sw, lam)
        else:
            raise AssertionError("bad record kind")
    nsw = len(sweeps)
    if sorted(sweeps) != list(range(nsw)) or (closure is not None and closure[0] != nsw):
        raise AssertionError("step order")
    Dq = D
    SCL = SC * LDEN

    def terms(lam, sj):
        s1 = 0
        elo, ehi = {}, {}
        for p, L in lam:
            s1 += L * g0hi[p]
            lo_, hi_ = Glo[p], Ghi[p]
            for k, v in lo_.items():
                elo[k] = elo.get(k, 0) + L * v
                ehi[k] = ehi.get(k, 0) + L * hi_[k]
        if sj is not None:
            j, s = sj
            elo[j] = elo.get(j, 0) + s * SCL
            ehi[j] = ehi.get(j, 0) + s * SCL
        s2 = 0
        for k in elo:
            s2 += max(abs(elo[k]), abs(ehi[k])) * beta[k]
        return s1, s2

    nl = 0
    for sw in range(nsw):
        q = qup(Hs, beta)
        new = list(beta)
        tg = {}
        for (j, s) in sweeps[sw]:
            tg.setdefault(j, []).append(s)
        for j, ss in tg.items():
            if sorted(ss) != [-1, 1]:
                raise AssertionError("both signs needed")
            bmax = None
            for s in (1, -1):
                lam = sweeps[sw][(j, s)]
                nl += 1
                s1, s2 = terms(lam, (j, s))
                s3 = sum(L * q[p] for p, L in lam)
                b = Fraction(s1, SCL) / Dq + Fraction(s2, SCL * BDEN) + Dq / 2 * Fraction(s3, LDEN << 100)
                bmax = b if bmax is None else max(bmax, b)
            if bmax < 0:
                return True, beta, nl
            bn = -((-bmax.numerator * BDEN) // bmax.denominator)
            if bn < new[j]:
                new[j] = bn
        beta = new
    if closure is not None:
        lam = closure[1]
        nl += 1
        q = qup(Hs, beta)
        s1, s2 = terms(lam, None)
        s3 = sum(L * q[p] for p, L in lam)
        v = Fraction(s1, SCL) + Dq * Fraction(s2, SCL * BDEN) + Dq * Dq / 2 * Fraction(s3, LDEN << 100)
        if v < 0:
            return True, beta, nl
    return False, beta, nl


def load(base):
    meta = json.load(open(base + ".json"))
    z = np.load(base + ".npz")
    if meta.get("lgrid_log2") != 48 or meta.get("bgrid_log2") != 40 or Fraction(meta.get("hinf")) != HINF \
            or Fraction(meta.get("D")) != D:
        raise AssertionError("header tamper")
    return meta, z["rec"], z["idx"], z["num"]


def main():
    mode = sys.argv[1]
    t0 = time.process_time()
    syst = load_systems()
    res = dict(checker="B", mode=mode)
    ok = True
    fails = []
    if mode in ("leaves", "level", "nodes"):
        rdir = sys.argv[2]
        DL = Fraction(sys.argv[3])
        dk = Fraction(sys.argv[4]) if mode == "level" else None
        bases = sorted(os.path.join(rdir, f[:-5]) for f in os.listdir(rdir) if f.startswith("shard_") and f.endswith(".json"))
        boxes, nleaf, nsys, nlam, ninner = [], 0, 0, 0, 0
        for base in bases:
            meta, rec, idx, num = load(base)
            for li, lf in enumerate(meta["leaves"]):
                if mode == "nodes":          # explicit boxes (negative controls): containment only, no tiling
                    lo, hi = [Fraction(x) for x in lf["lo"]], [Fraction(x) for x in lf["hi"]]
                    if not all(-D <= a <= b <= D for a, b in zip(lo, hi)):
                        raise AssertionError("box outside domain")
                else:
                    lo, hi = box_of(lf["path"])
                if mode == "leaves" and lf["path"].split("/")[0] == "40":
                    raise AssertionError("central box inside a fixed-side leaf run")
                if Fraction(lf["DL"]) != DL:
                    raise AssertionError("DL tamper")
                boxes.append((lo, hi))
                p0 = [(a + b) / 2 for a, b in zip(lo, hi)]
                beta0 = [BDEN] * 39
                for i, k in enumerate(PIDX):
                    hb_ = (hi[i] - lo[i]) / 2 / D
                    beta0[k] = -((-hb_.numerator * BDEN) // hb_.denominator)   # rounded UP (sound: monotone)
                isin = dk is not None and all(max(abs(a), abs(b)) < dk for a, b in zip(lo, hi))
                data = prepare(p0, syst, DL)
                sel = rec[rec[:, 0] == li]
                leaf_ok = True
                for si in range(128):
                    rs = sel[sel[:, 1] == si]
                    recs = [tuple(int(v) for v in r[2:8]) for r in rs]
                    if not recs:
                        leaf_ok = False; fails.append((lf["path"], si, "missing")); break
                    closed, beta, nl = replay(recs, idx, num, data[si], beta0)
                    nsys += 1; nlam += nl
                    if closed:
                        continue
                    if isin and max(beta[k] for k in FIBRE) * D < dk * BDEN:
                        ninner += 1
                        continue
                    leaf_ok = False; fails.append((lf["path"], si, "not closed")); break
                nleaf += leaf_ok
            print("  shard %s: leaves ok %d fails %d cpu %.0fs" % (os.path.basename(base), nleaf, len(fails),
                  time.process_time() - t0), flush=True)
        ntile = tiling(boxes, with_central=(mode == "level")) if mode != "nodes" else len(boxes)
        ok = not fails and nleaf == len(boxes) and ntile == len(boxes) and nleaf > 0
        res.update(run=rdir, DL=str(DL), delta_k=str(dk) if dk is not None else None, leaves=len(boxes),
                   leaves_ok=nleaf, systems_verified=nsys, inner_systems=ninner, lambdas=nlam, tiling=ntile)
    elif mode == "central":
        base, DL, target = sys.argv[2], Fraction(sys.argv[3]), Fraction(sys.argv[4])
        meta, rec, idx, num = load(base)
        lf = meta["leaves"][0]
        if len(meta["leaves"]) != 1 or lf["path"] != "C" or Fraction(lf["DL"]) != DL:
            raise AssertionError("central tamper")
        if [Fraction(x) for x in lf["lo"]] != [-HC] * 4 or [Fraction(x) for x in lf["hi"]] != [HC] * 4:
            raise AssertionError("central box tamper")
        beta0 = [BDEN] * 39
        hb_ = HC / D
        for k in PIDX:
            beta0[k] = -((-hb_.numerator * BDEN) // hb_.denominator)           # rounded UP (sound: monotone)
        data = prepare([Fraction(0)] * 4, syst, DL)
        worst = Fraction(0)
        nsys = nlam = 0
        for si in range(128):
            rs = rec[rec[:, 1] == si]
            recs = [tuple(int(v) for v in r[2:8]) for r in rs]
            closed, beta, nl = replay(recs, idx, num, data[si], beta0)
            nsys += 1; nlam += nl
            if syst[si]["kind"] == "alt":
                if not closed:
                    fails.append((si, "alt not closed"))
            else:
                if closed:
                    fails.append((si, "cls closed although E1 feasible"))
                    continue
                fb = Fraction(max(beta[k] for k in FIBRE), BDEN) * D
                worst = max(worst, fb)
                if fb > target:
                    fails.append((si, "fibre bound %.6f" % float(fb)))
        ok = not fails
        res.update(base=base, DL=str(DL), target=str(target), systems=nsys, lambdas=nlam, worst_fibre_bound=str(worst),
                   worst_float=float(worst))
    else:
        raise SystemExit("mode")
    res.update(ok=ok, nfails=len(fails), fails=fails[:20], cpu_s=round(time.process_time() - t0, 1))
    name = os.path.basename(os.path.normpath(sys.argv[2]))
    json.dump(res, open(os.path.join(HERE, "..", "logs", "checkB_%s_%s.json" % (mode, name)), "w"), indent=1)
    print("CHECK-B", json.dumps({k: v for k, v in res.items() if k != "fails"}), "fails:", res["fails"][:5])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    try:
        main()
    except AssertionError as e:
        print("CHECK-B REJECT:", e)
        sys.exit(1)
