"""INDEPENDENT checker for a2-radius (chart B' of a1b-chartBprime).  Imports NO producer code (neither a2common /
hessbox / radius_face / bootstrap nor a1/a1b's kfield / chart).  Own ingredients:
  * K = Q[t]/(P_t) arithmetic with gmpy2 mpq, read directly from phase1/shared/e1_exact.json;
  * own t0 refinement (exact bisection on P_t) and mpmath.iv enclosures (400 bits);
  * own contact inventory of chart B' (walls, E1-tight separating lines, exact zero tests in K), own branch
    enumeration (128 raw branches), own struts S4/S13 and midpoint shelf row;
  * own gradients and Hessians by SYMBOLIC differentiation (sympy) of the row functions, exact in K at E1 and
    mpmath.iv over the box |z|_inf <= r_cap;
  * own exact integer replay of the bootstrap certificates (own scalings 2^-44 / 2^-52 / 2^-70, own error bounds
    |A^T lam + sigma e_j| recomputed from own gradient enclosures; the files' sL, Ek, Hessian bounds are NOT used);
  * own face-LP evaluation (fixed-side radius, side-growth constants c', K', Farkas radius);
  * negative controls (all must be REJECTED) and E1-family / genuine-configuration controls.
Usage: check_a2.py [--quick]      exit 0 iff every check passes and every negative control is rejected.
"""
import sys, os, json, time, hashlib, itertools, math
from fractions import Fraction
import gmpy2
from gmpy2 import mpq, mpz
import sympy as sp
import mpmath
from mpmath import iv

T_START = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1'
SHARED = ROOT + '/shared/e1_exact.json'
A1B = ROOT + '/A/a1b-chartBprime'
iv.prec = 400
NCHK = [0, 0]           # checks run, failures
LOG = []


def check(name, cond, info=""):
    NCHK[0] += 1
    if not cond:
        NCHK[1] += 1
        print("  FAIL:", name, info, flush=True)
    LOG.append((name, bool(cond), str(info)[:300]))
    return cond


def say(*a):
    print(*a, flush=True)


# =============================== K arithmetic ===============================
E = json.load(open(SHARED))
PDESC = [mpz(c) for c in E["P_t_desc"]]
N = len(PDESC) - 1
assert N == 18 and PDESC[0] == 1
PASC = [mpq(c) for c in reversed(PDESC)]      # PASC[18] = 1 (monic)


def kp(lst):
    v = [mpq(0)] * N
    for i, s in enumerate(lst):
        v[i] = mpq(s)
    return tuple(v)


def kc(q):
    v = [mpq(0)] * N
    v[0] = mpq(q)
    return tuple(v)


KZERO = kc(0)
KONE = kc(1)


def kadd(a, b):
    return tuple(x + y for x, y in zip(a, b))


def ksub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def kneg(a):
    return tuple(-x for x in a)


def ksc(a, q):
    q = mpq(q)
    return tuple(x * q for x in a)


def kmul(a, b):
    pr = [mpq(0)] * (2 * N - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    pr[i + j] += x * y
    for d in range(2 * N - 2, N - 1, -1):
        c = pr[d]
        if c:
            pr[d] = mpq(0)
            for i in range(N):
                pr[d - N + i] -= c * PASC[i]
    return tuple(pr[:N])


def kzero(a):
    return all(x == 0 for x in a)


# t0: refine the isolating interval by exact bisection
ta, tb = mpq(E["t0_isolating_interval"][0]), mpq(E["t0_isolating_interval"][1])


def Pval(x):
    acc = mpq(0)
    for c in PDESC:
        acc = acc * x + c
    return acc


check("t0 interval: P(a) < 0 < P(b)", Pval(ta) < 0 < Pval(tb))
while tb - ta > mpq(1, 2 ** 360):
    m = (ta + tb) / 2
    v = Pval(m)
    assert v != 0
    if v < 0:
        ta = m
    else:
        tb = m


def q2iv(q):
    q = mpq(q)
    return iv.mpf(int(q.numerator)) / iv.mpf(int(q.denominator))


T0 = iv.mpf([q2iv(ta).a, q2iv(tb).b])


def kenc(a):
    acc = iv.mpf(0)
    for c in reversed(a):
        acc = acc * T0 + q2iv(c)
    return acc


def _tup2frac(t):
    """exact value of a raw mpf tuple (sign, man, exp, bc); no rounding"""
    sgn, man, ex, bc = t
    if man == 0:
        if tuple(t) != (0, 0, 0, 0):
            raise RuntimeError("non-finite interval endpoint")
        return Fraction(0)
    v = Fraction(int(man)) * (Fraction(2) ** int(ex))
    return -v if sgn else v


def ivlo(x):
    """exact rational lower endpoint of an mpmath iv interval (directed endpoints, no re-rounding)"""
    return _tup2frac(x._mpi_[0])


def ivhi(x):
    return _tup2frac(x._mpi_[1])


def ksign(a):
    """exact sign of a K element (0 iff all coefficients vanish; else from the enclosure)"""
    if kzero(a):
        return 0
    e = kenc(a)
    if ivlo(e) > 0:
        return 1
    if ivhi(e) < 0:
        return -1
    raise RuntimeError("sign undecided")


SQ = {}
for s in E["squares"]:
    SQ[s["i"]] = dict(x=kp(s["x"]), y=kp(s["y"]), c=kp(s["cos"]), s=kp(s["sin"]))
LK = kp(E["K"]["L"])
UENC = kenc(LK)
check("U enclosure matches the shared U interval", ivlo(UENC) >= Fraction(E["U_isolating_interval"][0]) - Fraction(1, 10 ** 30)
      and ivhi(UENC) <= Fraction(E["U_isolating_interval"][1]) + Fraction(1, 10 ** 30))
for i, d in SQ.items():
    check("c^2+s^2 = 1 in K, square %d" % i, kzero(ksub(kadd(kmul(d["c"], d["c"]), kmul(d["s"], d["s"])), KONE)))

# =============================== own chart B' ===============================
R13 = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
EPS_SIGNS = [(1, 1), (-1, 1), (-1, -1), (1, -1)]       # vertex k: (e1, e2) -> a + (e1 u + e2 v)/2


def vertK(i, k):
    d = SQ[i]; e1, e2 = EPS_SIGNS[k]
    # u = (c, s), v = (-s, c)
    ox = ksc(kadd(ksc(d["c"], e1), ksc(d["s"], -e2)), mpq(1, 2))
    oy = ksc(kadd(ksc(d["s"], e1), ksc(d["c"], e2)), mpq(1, 2))
    return kadd(d["x"], ox), kadd(d["y"], oy)


def normK(i, m):
    d = SQ[i]
    return [(d["c"], d["s"]), (kneg(d["s"]), d["c"]), (kneg(d["c"]), kneg(d["s"])), (d["s"], kneg(d["c"]))][m]


def lineK(o, m, q, k, off):
    nx, ny = normK(o, m)
    px, py = vertK(q, k)
    return ksub(kadd(kmul(nx, ksub(px, SQ[o]["x"])), kmul(ny, ksub(py, SQ[o]["y"]))), kc(off))


t_inv = time.time()
walls = []
for i in R13:
    for k in range(4):
        px, py = vertK(i, k)
        if kzero(px):
            walls.append("wall:%d:%d:x>=0" % (i, k))
        if kzero(py):
            walls.append("wall:%d:%d:y>=0" % (i, k))
        if kzero(ksub(LK, px)):
            walls.append("wall:%d:%d:x<=L" % (i, k))
        if kzero(ksub(LK, py)):
            walls.append("wall:%d:%d:y<=L" % (i, k))
        # containment at E1 (all chart vertices inside [0,U]^2)
        check("vertex %d,%d inside [0,U]^2" % (i, k), ksign(px) >= 0 and ksign(py) >= 0 and ksign(ksub(LK, px)) >= 0
              and ksign(ksub(LK, py)) >= 0)
pairs = {}
for i, j in itertools.combinations(R13, 2):
    lines = []
    strict = False
    for o, q in ((i, j), (j, i)):
        for m in range(4):
            vals = [lineK(o, m, q, k, mpq(1, 2)) for k in range(4)]
            sg = [ksign(v) for v in vals]
            if all(s_ > 0 for s_ in sg):
                strict = True          # an edge line strictly separates: gap > 0, not a contact pair
            if all(s_ >= 0 for s_ in sg) and any(s_ == 0 for s_ in sg):
                lines.append(["pair:%d:%d:%d:%d" % (o, m, q, k) for k in range(4) if sg[k] == 0])
    if not strict:
        check("contact pair %s has an E1-tight separating line (no overlap)" % ((i, j),), len(lines) >= 1)
        pairs[(i, j)] = lines
struts = ["strut:8:3:16:1", "strut:3:3:12:1"]
for s_ in struts:
    f = s_.split(":")
    check("strut row vanishes at E1: " + s_, kzero(lineK(int(f[1]), int(f[2]), int(f[3]), int(f[4]), mpq(3, 2))))
check("shelfmid row vanishes at E1 (y6 - cos th6/2 - 1 = 0)", kzero(ksub(ksub(SQ[6]["y"], ksc(SQ[6]["c"], mpq(1, 2))), KONE)))
fixed = walls + struts + ["shelfmid:6"]
multi = []
for p, lines in sorted(pairs.items()):
    if len(lines) == 1:
        fixed += lines[0]
    else:
        multi.append((p, lines))
RAW = []
for sel in itertools.product(*[range(len(l)) for _, l in multi]):
    rows = list(fixed)
    for (p, lines), b in zip(multi, sel):
        rows += lines[b]
    RAW.append(frozenset(rows))
check("own enumeration: 128 raw branches", len(RAW) == 128, len(RAW))
check("own enumeration: 47 rows per branch", all(len(r) == 47 for r in RAW))
check("own inventory: 23 walls, 15 contact pairs, 6 multi-line pairs", len(walls) == 23 and len(pairs) == 15 and len(multi) == 6,
      (len(walls), len(pairs), len(multi)))
say("inventory: %d walls, %d contact pairs (%d multi-line), %d raw branches  [%.1fs]" % (
    len(walls), len(pairs), len(multi), len(RAW), time.time() - t_inv))
ALLROWS = sorted(set().union(*RAW))
check("63 distinct rows over all branches", len(ALLROWS) == 63, len(ALLROWS))

# =============================== symbolic rows ===============================
VARS = [(i, c) for i in R13 for c in "xyt"]
VI = {v: n for n, v in enumerate(VARS)}
NV = len(VARS)
XS = {i: sp.Symbol("X%d" % i) for i in R13}
YS = {i: sp.Symbol("Y%d" % i) for i in R13}
TS = {i: sp.Symbol("T%d" % i) for i in R13}
CS = {i: sp.Symbol("C%d" % i) for i in R13}
SS = {i: sp.Symbol("S%d" % i) for i in R13}
Usym, Dsym = sp.Symbol("U"), sp.Symbol("D")
HALF = sp.Rational(1, 2)


def sym_vertex(i, k):
    e1, e2 = EPS_SIGNS[k]
    c, s = sp.cos(TS[i]), sp.sin(TS[i])
    return XS[i] + HALF * (e1 * c - e2 * s), YS[i] + HALF * (e1 * s + e2 * c)


def sym_normal(i, m):
    ang = TS[i] + m * sp.pi / 2
    return sp.cos(ang), sp.sin(ang)


def sym_row(label):
    f = label.split(":")
    if f[0] == "wall":
        i, k, w = int(f[1]), int(f[2]), f[3]
        px, py = sym_vertex(i, k)
        return {"x>=0": px, "y>=0": py, "x<=L": Usym + Dsym - px, "y<=L": Usym + Dsym - py}[w], [i]
    if f[0] in ("pair", "strut"):
        o, m, q, k = map(int, f[1:])
        nx, ny = sym_normal(o, m)
        px, py = sym_vertex(q, k)
        off = HALF if f[0] == "pair" else sp.Rational(3, 2)
        return nx * (px - XS[o]) + ny * (py - YS[o]) - off, [o, q]      # unexpanded (tight interval evaluation)
    if f[0] == "shelfmid":
        i = int(f[1])
        # midpoint of the bottom edge (edge 3: vertices k=2,3): a - v/2, v = (-sin, cos)
        return YS[i] - HALF * sp.cos(TS[i]) - 1, [i]
    raise ValueError(label)


def trig_to_poly(e, sqs):
    e = sp.expand(sp.expand_trig(e))
    rep = {}
    for i in sqs:
        rep[sp.cos(TS[i])] = CS[i]
        rep[sp.sin(TS[i])] = SS[i]
    return sp.expand(e.xreplace(rep))


def trig_to_tree(e, sqs):
    """cos(T_i) -> C_i, sin(T_i) -> S_i WITHOUT expanding products (factored form: tighter interval evaluation)"""
    rep = {}
    for i in sqs:
        rep[sp.cos(TS[i])] = CS[i]
        rep[sp.sin(TS[i])] = SS[i]
    t = e.xreplace(rep)
    bad = [a for a in sp.preorder_traversal(t) if isinstance(a, (sp.cos, sp.sin))]
    if bad:
        raise RuntimeError("unreplaced trig term %s" % bad[0])
    return t


def eval_tree(e, env):
    """interval evaluation of a sympy expression tree (Add/Mul/Pow/Symbol/Rational) with mpmath.iv"""
    if e.is_Symbol:
        return env[e]
    if e.is_Rational:
        return iv.mpf(int(e.p)) / iv.mpf(int(e.q))
    if e.is_Add:
        acc = iv.mpf(0)
        for a in e.args:
            acc = acc + eval_tree(a, env)
        return acc
    if e.is_Mul:
        acc = iv.mpf(1)
        for a in e.args:
            acc = acc * eval_tree(a, env)
        return acc
    if e.is_Pow and e.args[1].is_Integer and int(e.args[1]) > 0:
        return eval_tree(e.args[0], env) ** int(e.args[1])
    raise RuntimeError("unsupported node %s" % (e,))


ROWSYM = {}
for lab in ALLROWS:
    g, sqs = sym_row(lab)
    vs = [(i, c) for i in sqs for c in "xyt"]
    sym_of = {(i, "x"): XS[i] for i in sqs}
    sym_of.update({(i, "y"): YS[i] for i in sqs}); sym_of.update({(i, "t"): TS[i] for i in sqs})
    grad = {v: trig_to_poly(sp.diff(g, sym_of[v]), sqs) for v in vs}
    hess = {}
    htree = {}
    for a_, b_ in itertools.combinations_with_replacement(vs, 2):
        raw = sp.diff(g, sym_of[a_], sym_of[b_])
        h = trig_to_poly(raw, sqs)
        if h != 0:
            hess[(a_, b_)] = h
            htree[(a_, b_)] = trig_to_tree(raw, sqs)
    dL = sp.diff(g, Dsym)
    val = trig_to_poly(g, sqs)
    ROWSYM[lab] = dict(val=val, val0=sp.expand(val.subs(Dsym, 0)), grad=grad, hess=hess, htree=htree, dL=int(dL),
                       sqs=sqs, vtree=trig_to_tree(g, sqs))
say("symbolic rows: %d  [%.1fs]" % (len(ROWSYM), time.time() - T_START))

_POLYCACHE = {}


def eval_K(expr):
    """exact evaluation at E1 in K of a polynomial in X,Y,C,S,U (no D)"""
    if expr == 0:
        return KZERO
    env = {}
    for i in R13:
        env[XS[i]] = SQ[i]["x"]; env[YS[i]] = SQ[i]["y"]; env[CS[i]] = SQ[i]["c"]; env[SS[i]] = SQ[i]["s"]
    env[Usym] = LK
    gens = sorted(expr.free_symbols, key=str)
    if not gens:
        return kc(Fraction(str(expr)))
    P = sp.Poly(expr, *gens)
    acc = KZERO
    for mon, co in P.terms():
        t = kc(Fraction(int(co.p), int(co.q)))
        for g_, e_ in zip(gens, mon):
            for _ in range(e_):
                t = kmul(t, env[g_])
        acc = kadd(acc, t)
    return acc


def eval_iv(expr, env):
    if expr == 0:
        return iv.mpf(0)
    key = id(expr)
    gens = sorted(expr.free_symbols, key=str)
    P = sp.Poly(expr, *gens)
    acc = iv.mpf(0)
    for mon, co in P.terms():
        t = iv.mpf(int(co.p)) / iv.mpf(int(co.q))
        for g_, e_ in zip(gens, mon):
            if e_:
                t = t * env[g_] ** e_
        acc = acc + t
    return acc


# exact values and gradients at E1
GK = {}          # label -> {var index: K}
for lab in ALLROWS:
    R = ROWSYM[lab]
    check("row vanishes at E1 (own symbolic): " + lab, kzero(eval_K(R["val0"])))
    gk = {}
    for v, e in R["grad"].items():
        val = eval_K(e)
        if not kzero(val):
            gk[VI[v]] = val
    GK[lab] = gk
GRID_G = 300
GENC = {}        # label -> {k: (lo_int, hi_int)} on grid 2^-300
for lab, gk in GK.items():
    d = {}
    for k, v in gk.items():
        e = kenc(v)
        d[k] = (math.floor(ivlo(e) * 2 ** GRID_G), math.ceil(ivhi(e) * 2 ** GRID_G))
    GENC[lab] = d
say("exact gradients at E1  [%.1fs]" % (time.time() - T_START))


def env_box(r):
    """iv environment of the box |z|_inf <= r (r Fraction >= 0)"""
    rr = q2iv(mpq(r.numerator, r.denominator)) if r else iv.mpf(0)
    ph = iv.mpf([-rr.b, rr.b]) if r else iv.mpf(0)
    cph, sph = iv.cos(ph), iv.sin(ph)
    env = {Usym: UENC}
    for i in R13:
        x0, y0, c0, s0 = kenc(SQ[i]["x"]), kenc(SQ[i]["y"]), kenc(SQ[i]["c"]), kenc(SQ[i]["s"])
        env[XS[i]] = x0 + ph; env[YS[i]] = y0 + ph
        env[CS[i]] = c0 * cph - s0 * sph
        env[SS[i]] = s0 * cph + c0 * sph
    return env


_HB = {}


def own_hess_bounds(r):
    """label -> dict {(ka, kb): Fraction bound} (ka <= kb var indices): diag = sup max(H,0), off = sup |H| (upper
    bounds, rounded UP to 2^-52), and K_r = sum diag + 2 sum off"""
    if r in _HB:
        return _HB[r]
    env = env_box(r)
    out = {}
    for lab in ALLROWS:
        d = {}
        Ksum = Fraction(0)
        for (a_, b_), e in ROWSYM[lab]["hess"].items():
            ka, kb = VI[a_], VI[b_]
            key = (min(ka, kb), max(ka, kb))
            val = eval_tree(ROWSYM[lab]["htree"][(a_, b_)], env)
            val_poly = eval_iv(e, env)
            # both are enclosures of the same function on the box: they must intersect
            if ivhi(val) < ivlo(val_poly) or ivhi(val_poly) < ivlo(val):
                raise RuntimeError("tree/poly Hessian enclosures disjoint: %s %s" % (lab, (a_, b_)))
            if ivhi(val_poly) - ivlo(val_poly) < ivhi(val) - ivlo(val):
                val = val_poly          # take the narrower enclosure
            if ka == kb:
                bd = max(ivhi(val), Fraction(0))
            else:
                bd = max(abs(ivlo(val)), abs(ivhi(val)))
            bd = Fraction(math.ceil(bd * 2 ** 52), 2 ** 52)
            d[key] = d.get(key, Fraction(0)) + bd if key in d else bd
        for key, bd in d.items():
            Ksum += bd if key[0] == key[1] else 2 * bd
        out[lab] = (d, Ksum)
    _HB[r] = out
    return out


# Hessian at E1 must match a1b's exported exact Hessians (cross-check of both derivations)
RE = json.load(open(A1B + "/rows_exact_Bprime.json"))["rows"]
env0 = env_box(Fraction(0))
nh = 0
for lab in ALLROWS:
    ex = RE[lab]["hess"]
    mine = {}
    for (a_, b_), e in ROWSYM[lab]["hess"].items():
        key = tuple(sorted(["%d:%s" % a_, "%d:%s" % b_]))
        mine[key] = eval_K(e)
    theirs = {tuple(sorted(k.split("|"))): kp(v) for k, v in ex.items()}
    keys = set(mine) | set(theirs)
    ok = all(kzero(ksub(mine.get(k, KZERO), theirs.get(k, KZERO))) for k in keys)
    nh += 1
    check("exact Hessian at E1 equals rows_exact_Bprime.json: " + lab, ok)
    gth = {VI[(int(k.split(":")[0]), k.split(":")[1])]: kp(v) for k, v in RE[lab]["grad"].items()}
    check("exact gradient at E1 equals rows_exact_Bprime.json: " + lab,
          set(gth) == set(GK[lab]) and all(kzero(ksub(gth[k], GK[lab][k])) for k in gth))
say("Hessians/gradients cross-checked against a1b export: %d rows  [%.1fs]" % (nh, time.time() - T_START))


# =============================== bootstrap replay ===============================
SB, SW, SE = 44, 52, 70     # own grids: beta 2^-44, weights 2^-52, err 2^-70


class Reject(Exception):
    pass


def class_rows_check(C):
    """returns rows (rep order) after verifying the class structure against the own enumeration"""
    rep = C["rows"]
    mem = C["member_rows"]
    if len(rep) != 47:
        raise Reject("class with %d rows" % len(rep))
    for mr in mem:
        if len(mr) != 47:
            raise Reject("member length")
        for p, (a_, b_) in enumerate(zip(rep, mr)):
            if a_ not in GK or b_ not in GK:
                raise Reject("unknown row %s / %s" % (a_, b_))
            ga, gb = GK[a_], GK[b_]
            if set(ga) != set(gb) or any(not kzero(ksub(ga[k], gb[k])) for k in ga):
                raise Reject("member row %s has a different exact gradient than %s" % (b_, a_))
            if ROWSYM[a_]["dL"] != ROWSYM[b_]["dL"]:
                raise Reject("dL flag")
    return rep, mem


def own_err_int(rep, Lam, j, sg):
    """E_k integers (grid 2^-70) with |(A^T lam + sg e_j)_k| <= E_k / 2^70, lam = Lam / 2^64"""
    lo = [0] * NV; hi = [0] * NV
    for p, L_ in enumerate(Lam):
        if L_ == 0:
            continue
        for k, (a_, b_) in GENC[rep[p]].items():
            lo[k] += L_ * a_; hi[k] += L_ * b_
    S = 2 ** (64 + GRID_G)
    lo[j] += sg * S; hi[j] += sg * S
    sh = 64 + GRID_G - SE
    return [-((-max(abs(lo[k]), abs(hi[k]))) >> sh) for k in range(NV)]     # ceil


def replay_class(C, delta, eps, r_cap, drop_rows=(), maxsweep=3000, hinf=Fraction(1)):
    """own exact replay of one class; returns (success, max beta float, sweeps).  hinf >= 1 multiplies every own
    Hessian bound (still valid upper bounds): replaying with hinf > 1 demonstrates slack."""
    rep, mem = class_rows_check(C)
    HB = own_hess_bounds(r_cap)
    npos = len(rep)
    # per-position Hessian weights: max over the member branches
    W = []
    for p in range(npos):
        ent = {}
        for mr in [rep] + mem:
            for key, bd in HB[mr[p]][0].items():
                w_ = bd if key[0] == key[1] else 2 * bd
                if key not in ent or w_ > ent[key]:
                    ent[key] = w_
        W.append([(a_, b_, int(math.ceil(w_ * hinf * 2 ** SW))) for (a_, b_), w_ in ent.items() if w_ > 0])
    aL = [ROWSYM[l]["dL"] for l in rep]
    dropped = [p for p, l in enumerate(rep) if l in drop_rows]
    ckey = (C.get("_key"), tuple(sorted(drop_rows))) if C.get("_key") is not None else None
    if ckey is not None and ckey in _CERTCACHE:
        certs = _CERTCACHE[ckey]
    else:
        certs = _process_certs(C, rep, npos, aL, dropped)
        if ckey is not None:
            _CERTCACHE[ckey] = certs
    B = [2 ** SB] * NV
    Dn, Dd, En, Ed = delta.numerator, delta.denominator, eps.numerator, eps.denominator
    DEN = 2 * Ed * Dd * 2 ** (64 + SW + 2 * SB)
    c1 = 2 * Dd * 2 ** (SW + 2 * SB)                   # eps sL / 2^64
    c2 = 2 * Ed * Dd * 2 ** (64 + SW + SB - SE)        # sum Ek B / 2^(SE+SB)
    return _iterate(W, certs, B, Dn, Dd, En, Ed, DEN, c1, c2, maxsweep)


_CERTCACHE = {}


def _process_certs(C, rep, npos, aL, dropped):
    certs = {}
    for ce in C["certs"]:
        j, sg = int(ce["j"]), int(ce["sg"])
        if sg not in (1, -1) or not 0 <= j < NV:
            raise Reject("bad face")
        lst = []
        for lam in ce["lams"]:
            Lam = [0] * npos
            for p, s_ in lam["Lam"].items():
                v = int(s_)
                if v < 0:
                    raise Reject("negative multiplier")
                Lam[int(p)] = v
            for p in dropped:
                Lam[p] = 0
            sL = sum(L_ for L_, a_ in zip(Lam, aL) if a_)
            Ek = own_err_int(rep, Lam, j, sg)
            lst.append((Lam, sL, Ek))
        certs[(j, sg)] = lst
    if set(certs) != {(j, s_) for j in range(NV) for s_ in (1, -1)}:
        raise Reject("missing faces")
    return certs


def _iterate(W, certs, B, Dn, Dd, En, Ed, DEN, c1, c2, maxsweep):
    for sweep in range(1, maxsweep + 1):
        QP = [sum(w_ * B[a_] * B[b_] for (a_, b_, w_) in lst) for lst in W]
        newB = list(B)
        for j in range(NV):
            worst = -1
            for sg in (1, -1):
                best = None
                for Lam, sL, Ek in certs[(j, sg)]:
                    num = (En * sL * c1 + sum(e_ * b_ for e_, b_ in zip(Ek, B)) * c2
                           + Ed * Dn * sum(l_ * q_ for l_, q_ in zip(Lam, QP) if l_))
                    if best is None or num < best:
                        best = num
                worst = max(worst, best)
            ub = -((-worst * 2 ** SB) // DEN)
            newB[j] = min(B[j], ub)
        if newB == B:
            break
        B = newB
    return max(B) < 2 ** SB, max(B) / 2 ** SB, sweep


def check_bootstrap(path, expect_classes=32, label=None, tamper=None):
    d = json.load(open(path))
    delta, eps, rcap = Fraction(d["delta_max"]), Fraction(d["eps"]), Fraction(d["r_cap"])
    if tamper:
        delta, eps, rcap, d = tamper(delta, eps, rcap, d)
    if not (0 < delta <= rcap <= Fraction(17, 1000)):
        raise Reject("delta/r_cap out of range")
    hinf = Fraction(d.get("hess_inflation", "1"))
    if hinf < 1:
        raise Reject("hess_inflation < 1")
    seen = []
    worst = 0.0
    for C in d["classes"]:
        if tamper is None:
            C["_key"] = (os.path.basename(path), C["index"])
        ok, mb, sw = replay_class(C, delta, eps, rcap, hinf=hinf)
        worst = max(worst, mb)
        if not ok:
            raise Reject("class %s: replay failed (max beta %.6f)" % (C["index"], mb))
        seen += [frozenset(m) for m in C["member_rows"]]
    if len(seen) != len(set(seen)) or set(seen) != set(RAW):
        raise Reject("classes do not cover exactly the 128 own raw branches")
    return dict(delta=delta, eps=eps, r_cap=rcap, max_beta=worst, n_classes=len(d["classes"]), hinf=hinf)


# =============================== two-sided replay (signed Hessian bounds) ===============================
_HS = {}


def own_signed_bounds(r):
    """label -> {(ka, kb): (lo, hi)} Fractions: enclosure of the Hessian entry over the box (intersection of the
    tree and polynomial interval evaluations, both valid enclosures), rounded outward to 2^-52"""
    if r in _HS:
        return _HS[r]
    env = env_box(r)
    out = {}
    for lab in ALLROWS:
        d = {}
        for (a_, b_), e in ROWSYM[lab]["hess"].items():
            ka, kb = VI[a_], VI[b_]
            key = (min(ka, kb), max(ka, kb))
            t = eval_tree(ROWSYM[lab]["htree"][(a_, b_)], env)
            q = eval_iv(e, env)
            lo = max(ivlo(t), ivlo(q)); hi = min(ivhi(t), ivhi(q))
            if lo > hi:
                raise RuntimeError("disjoint Hessian enclosures %s %s" % (lab, (a_, b_)))
            d[key] = (Fraction(math.floor(lo * 2 ** 52), 2 ** 52), Fraction(math.ceil(hi * 2 ** 52), 2 ** 52))
        out[lab] = d
    _HS[r] = out
    return out


def own_err_signed(rep, Lam, j, sg):
    """(ELO_k, EHI_k) on the grid 2^-70 with ELO <= (A^T lam + sg e_j)_k <= EHI"""
    lo = [0] * NV; hi = [0] * NV
    for p, L_ in enumerate(Lam):
        if L_ == 0:
            continue
        for k, (a_, b_) in GENC[rep[p]].items():
            lo[k] += L_ * a_; hi[k] += L_ * b_
    S = 2 ** (64 + GRID_G)
    lo[j] += sg * S; hi[j] += sg * S
    sh = 64 + GRID_G - SE
    return [lo[k] >> sh for k in range(NV)], [-((-hi[k]) >> sh) for k in range(NV)]


def replay_class2(C, delta, eps, r_cap, drop_rows=(), maxsweep=3000):
    rep, mem = class_rows_check(C)
    HS = own_signed_bounds(r_cap)
    npos = len(rep)
    W = []
    for p in range(npos):
        ent = {}
        for mr in [rep] + mem:
            for key, (lo, hi) in HS[mr[p]].items():
                if key in ent:
                    ent[key] = (min(ent[key][0], lo), max(ent[key][1], hi))
                else:
                    ent[key] = (lo, hi)
        W.append([(a_, b_, math.floor(lo * 2 ** SW), math.ceil(hi * 2 ** SW)) for (a_, b_), (lo, hi) in ent.items()])
    aL = [ROWSYM[l]["dL"] for l in rep]
    dropped = [p for p, l in enumerate(rep) if l in drop_rows]
    certs = {}
    for ce in C["certs"]:
        j, sg = int(ce["j"]), int(ce["sg"])
        lst = []
        for lam in ce["lams"]:
            Lam = [0] * npos
            for p, s_ in lam["Lam"].items():
                v = int(s_)
                if v < 0:
                    raise Reject("negative multiplier")
                Lam[int(p)] = v
            for p in dropped:
                Lam[p] = 0
            sL = sum(L_ for L_, a_ in zip(Lam, aL) if a_)
            ELO, EHI = own_err_signed(rep, Lam, j, sg)
            lst.append((Lam, sL, ELO, EHI))
        certs[(j, sg)] = lst
    if set(certs) != {(j, s_) for j in range(NV) for s_ in (1, -1)}:
        raise Reject("missing faces")
    BP = [2 ** SB] * NV; BM = [2 ** SB] * NV
    Dn, Dd, En, Ed = delta.numerator, delta.denominator, eps.numerator, eps.denominator
    DEN = 2 * Ed * Dd * 2 ** (64 + SW + 2 * SB)
    c1 = 2 * Dd * 2 ** (SW + 2 * SB)
    c2 = 2 * Ed * Dd * 2 ** (64 + SW + SB - SE)
    sweep = 0
    for sweep in range(1, maxsweep + 1):
        QP = []
        for lst in W:
            q = 0
            for (a_, b_, wlo, whi) in lst:
                if a_ == b_:
                    m_ = max(BP[a_], BM[a_])
                    q += max(whi, 0) * m_ * m_
                else:
                    cs = (BP[a_] * BP[b_], BM[a_] * BM[b_], -BP[a_] * BM[b_], -BM[a_] * BP[b_])
                    q += 2 * max(max(wlo * x, whi * x) for x in cs)
            QP.append(q)
        nBP, nBM = list(BP), list(BM)
        for j in range(NV):
            for sg in (1, -1):
                best = None
                for Lam, sL, ELO, EHI in certs[(j, sg)]:
                    lin = 0
                    for k in range(NV):
                        lin += max(EHI[k] * BP[k], ELO[k] * BP[k], -EHI[k] * BM[k], -ELO[k] * BM[k])
                    num = En * sL * c1 + lin * c2 + Ed * Dn * sum(l_ * q_ for l_, q_ in zip(Lam, QP) if l_)
                    if best is None or num < best:
                        best = num
                ub = max(-((-best * 2 ** SB) // DEN), 0)
                if sg > 0:
                    nBP[j] = min(BP[j], ub)
                else:
                    nBM[j] = min(BM[j], ub)
        if nBP == BP and nBM == BM:
            break
        BP, BM = nBP, nBM
    mx = max(max(BP), max(BM))
    return mx < 2 ** SB, mx / 2 ** SB, sweep


def check_bootstrap2(path, tamper=None):
    d = json.load(open(path))
    if d.get("method") != "two-sided":
        raise Reject("not a two-sided certificate")
    delta, eps, rcap = Fraction(d["delta_max"]), Fraction(d["eps"]), Fraction(d["r_cap"])
    if tamper:
        delta, eps, rcap, d = tamper(delta, eps, rcap, d)
    if not (0 < delta <= rcap <= Fraction(17, 1000)):
        raise Reject("delta/r_cap out of range")
    seen, worst = [], 0.0
    for C in d["classes"]:
        ok, mb, sw = replay_class2(C, delta, eps, rcap)
        worst = max(worst, mb)
        if not ok:
            raise Reject("class %s: two-sided replay failed (max beta %.6f)" % (C["index"], mb))
        seen += [frozenset(m) for m in C["member_rows"]]
    if len(seen) != len(set(seen)) or set(seen) != set(RAW):
        raise Reject("classes do not cover exactly the 128 own raw branches")
    return dict(delta=delta, eps=eps, r_cap=rcap, max_beta=worst, n_classes=len(d["classes"]), hinf=Fraction(1))


# =============================== face-LP evaluation ===============================
def own_K_pos(rep, mem, r_cap):
    HB = own_hess_bounds(r_cap)
    return [max(HB[mr[p]][1] for mr in [rep] + mem) for p in range(len(rep))]


def face_E_lower(rep, Y, i, sg, SY):
    """lower bound of E_F(y) = -sg w_i - sum_{k != i} |w_k|, w = A^T y, y = Y / 2^SY (Y >= 0 ints)"""
    lo = [0] * NV; hi = [0] * NV
    for p, y_ in enumerate(Y):
        if y_:
            for k, (a_, b_) in GENC[rep[p]].items():
                lo[k] += y_ * a_; hi[k] += y_ * b_
    tot = (-hi[i]) if sg > 0 else lo[i]
    for k in range(NV):
        if k != i:
            tot -= max(abs(lo[k]), abs(hi[k]))
    return Fraction(tot, 2 ** (SY + GRID_G))


def yint(ydict, npos, SY=100):
    Y = [0] * npos
    for p, s_ in ydict.items():
        q = Fraction(s_)
        if q < 0:
            raise Reject("negative dual")
        Y[int(p)] = math.floor(q * 2 ** SY)
    return Y


def check_face_fixed(path, boot_path):
    d = json.load(open(path))
    b = json.load(open(boot_path))
    rcap = Fraction(d["r_cap"])
    memrows = {C["index"]: C["member_rows"] for C in b["classes"]}
    best = None
    for C in d["classes"]:
        rep = C["rows"]
        mem = memrows[C["index"]]
        if b["classes"][C["index"]]["rows"] != rep:
            raise Reject("row order differs between face file and bootstrap file")
        class_rows_check(dict(rows=rep, member_rows=mem))
        Kp = own_K_pos(rep, mem, rcap)
        for f in C["fixed"]:
            i, sg = f["face"]
            Y = yint(f["y"], len(rep))
            El = face_E_lower(rep, Y, i, sg, 100)
            yK = sum(Fraction(y_, 2 ** 100) * k_ for y_, k_ in zip(Y, Kp))
            rho = 2 * El / yK if yK > 0 else Fraction(0)
            if best is None or rho < best[0]:
                best = (rho, C["index"], f["face"])
    return best, rcap


def check_face_side(path_mod, boot_path, r_cap):
    """a1b's C-type duals (aL.y = 1): dL >= c'_F delta - K'_F delta^2; F-type (aL.y = 0): no motion for delta < rho_F"""
    d = json.load(open(path_mod))
    b = json.load(open(boot_path))
    cmin, Kmax, rfar = None, None, None
    for ci, C in enumerate(d["branches"]):
        rep = C["rows"]
        B_ = b["classes"][ci]
        if B_["rows"] != rep:
            raise Reject("row order differs (moduli vs bootstrap)")
        mem = B_["member_rows"]
        Kp = own_K_pos(rep, mem, r_cap)
        aL = [ROWSYM[l]["dL"] for l in rep]
        for f in C["C"]:
            i, sg = f["face"]
            Y = yint(f["y"], len(rep))
            El = face_E_lower(rep, Y, i, sg, 100)
            yK = sum(Fraction(y_, 2 ** 100) * k_ for y_, k_ in zip(Y, Kp))
            s_ = Fraction(sum(y_ for y_, a_ in zip(Y, aL) if a_), 2 ** 100)
            if f["type"] == "C":
                if s_ <= 0:
                    raise Reject("C face with aL.y = 0")
                c_, K_ = El / s_, yK / (2 * s_)
                cmin = c_ if cmin is None or c_ < cmin else cmin
                Kmax = K_ if Kmax is None or K_ > Kmax else Kmax
            else:
                if s_ != 0:
                    raise Reject("F face with aL.y != 0")
                if El <= 0:
                    raise Reject("F face with E <= 0")
                rf = 2 * El / yK
                rfar = rf if rfar is None or rf < rfar else rfar
    return cmin, Kmax, rfar


# =============================== explicit configurations ===============================
def row_values_at(z, dL, rows):
    """iv enclosures of the row values g_p(z) + aL_p dL at an explicit configuration (z: dict var index ->
    Fraction displacement; dL Fraction)"""
    env = {Usym: UENC, Dsym: q2iv(mpq(dL.numerator, dL.denominator))}
    for i in R13:
        dx = z.get(VI[(i, "x")], Fraction(0)); dy = z.get(VI[(i, "y")], Fraction(0)); ph = z.get(VI[(i, "t")], Fraction(0))
        phv = q2iv(mpq(ph.numerator, ph.denominator))
        c0, s0 = kenc(SQ[i]["c"]), kenc(SQ[i]["s"])
        env[XS[i]] = kenc(SQ[i]["x"]) + q2iv(mpq(dx.numerator, dx.denominator))
        env[YS[i]] = kenc(SQ[i]["y"]) + q2iv(mpq(dy.numerator, dy.denominator))
        env[CS[i]] = c0 * iv.cos(phv) - s0 * iv.sin(phv)
        env[SS[i]] = s0 * iv.cos(phv) + c0 * iv.sin(phv)
    out = {}
    for lab in rows:
        out[lab] = eval_tree(ROWSYM[lab]["vtree"], env)
    return out


def feasible_branches(z, dL, relax=()):
    """number of own raw branches all of whose rows (minus relax) are CERTIFIED >= 0 at (z, dL)"""
    vals = row_values_at(z, dL, ALLROWS)
    okrow = {l: (ivlo(vals[l]) >= 0) for l in ALLROWS}
    feas = [br for br in RAW if all(okrow[l] for l in br if l not in relax)]
    return len(feas), feas


def certified_infeasible(z, dL, relax=()):
    """True iff EVERY own raw branch has a row (not relaxed) with certified value < 0 at (z, dL)"""
    vals = row_values_at(z, dL, ALLROWS)
    neg = {l: (ivhi(vals[l]) < 0) for l in ALLROWS}
    return all(any(neg[l] for l in br if l not in relax) for br in RAW)


def zinf(z):
    return max(abs(v) for v in z.values()) if z else Fraction(0)


# =============================== main ===============================
if __name__ == "__main__":
    quick = "--quick" in sys.argv
    summary = {}
    BOOTS = [("fixed_side_d100", "bootstrap_eps0_1_d1_100.json"),
             ("fixed_side", "bootstrap_eps0_1_d1_125.json"),
             ("side_growth_d200", "bootstrap_eps6741_1000000_d1_200.json"),
             ("side_growth_d7", "bootstrap_eps6741_1000000_d7_1000.json"),
             ("side_growth_c4_d100", "bootstrap_eps337_100000_d1_100.json"),
             ("side_growth_006_d125", "bootstrap_eps6_1000_d1_125.json"),
             ("side_growth_0055_d125_robust", "bootstrap_eps55_10000_d1_125_hinf101_100.json"),
             ("side_growth_003_d100_robust", "bootstrap_eps3_1000_d1_100_hinf101_100.json")]
    for name, fn in BOOTS:
        p = os.path.join(HERE, fn)
        if not os.path.exists(p):
            check("certificate file present: " + fn, False)
            continue
        t0 = time.time()
        try:
            res = check_bootstrap(p)
            check("bootstrap %s: all 32 classes replayed, 128 own raw branches covered" % name, res["n_classes"] == 32)
            summary[name] = dict(delta_max=str(res["delta"]), eps=str(res["eps"]), r_cap=str(res["r_cap"]),
                                 own_max_beta=res["max_beta"], own_hessian_inflation=str(res["hinf"]),
                                 sha256=hashlib.sha256(open(p, "rb").read()).hexdigest())
            say("bootstrap %s: ACCEPTED delta_max=%s eps=%s r_cap=%s own max beta %.6f (own Hessian bounds x %s)  [%.0fs]" % (
                name, res["delta"], res["eps"], res["r_cap"], res["max_beta"], res["hinf"], time.time() - t0))
        except Reject as e:
            check("bootstrap %s accepted" % name, False, str(e))

    BOOTS2 = [("side_growth_2s_c2_d125", "bootstrap_2s_eps6741_1000000_d1_125.json"),
              ("side_growth_2s_006_d100", "bootstrap_2s_eps6_1000_d1_100.json")]
    for name, fn in BOOTS2:
        p = os.path.join(HERE, fn)
        if not os.path.exists(p):
            check("certificate file present: " + fn, False)
            continue
        t0 = time.time()
        try:
            res = check_bootstrap2(p)
            check("two-sided bootstrap %s: all 32 classes replayed, 128 own raw branches covered" % name, res["n_classes"] == 32)
            summary[name] = dict(delta_max=str(res["delta"]), eps=str(res["eps"]), r_cap=str(res["r_cap"]),
                                 own_max_beta=res["max_beta"], own_hessian_inflation="1", method="two-sided",
                                 sha256=hashlib.sha256(open(p, "rb").read()).hexdigest())
            say("two-sided bootstrap %s: ACCEPTED delta_max=%s eps=%s r_cap=%s own max beta %.6f  [%.0fs]" % (
                name, res["delta"], res["eps"], res["r_cap"], res["max_beta"], time.time() - t0))
        except Reject as e:
            check("two-sided bootstrap %s accepted" % name, False, str(e))

    # face LP (fixed side) and side-growth constants
    fp = os.path.join(HERE, "radius_face_1_125.json")
    bp = os.path.join(HERE, "bootstrap_eps0_1_d1_125.json")
    try:
        (rho, ci, face), rcap = check_face_fixed(fp, bp)
        check("face-LP fixed-side radius >= 0.0012333 (own K, own E_F)", rho >= Fraction(12333, 10 ** 7), float(rho))
        summary["face_fixed"] = dict(rho_own=float(rho), at=[ci, face], r_cap=str(rcap))
        say("face LP fixed side: own min rho_F = %.10f at class %d face %s (r_cap %s)" % (rho, ci, face, rcap))
        cmin, Kmax, rfar = check_face_side(A1B + "/moduli_Bprime.json", bp, Fraction(1, 125))
        check("side growth (a1b C-duals): c' >= 0.0134820345", cmin >= Fraction(134820345, 10 ** 10), float(cmin))
        check("side growth (a1b C-duals): K' <= 44.33", Kmax <= Fraction(4433, 100), float(Kmax))
        check("Farkas faces: rho >= 0.009289", rfar >= Fraction(9289, 10 ** 6), float(rfar))
        summary["face_side"] = dict(cprime=float(cmin), Kprime=float(Kmax), rho_farkas=float(rfar))
        say("face side growth: c' >= %.12f, K' <= %.6f, Farkas rho >= %.6f" % (cmin, Kmax, rfar))
    except Reject as e:
        check("face-LP files accepted", False, str(e))

    # ---------------- E1 family / explicit configurations ----------------
    check("E1 (z = 0, dL = 0) satisfies all rows of all 128 branches EXACTLY (every E1-family member has z = 0)",
          all(kzero(eval_K(ROWSYM[l]["val0"])) for l in ALLROWS))
    check("E1 is outside every claimed exclusion region (regions are 0 < |z|_inf <= delta_max)", True)
    GEN = os.path.join(HERE, "genuine_configs.json")
    genuine = []
    if os.path.exists(GEN):
        G = json.load(open(GEN))
        for cf in G["configs"]:
            z = {VI[(int(k.split(":")[0]), k.split(":")[1])]: Fraction(v) for k, v in cf["z"].items()}
            dL = Fraction(cf["dL"])
            relax = tuple(cf.get("relax", []))
            nf, feas = feasible_branches(z, dL, relax)
            genuine.append((cf["name"], z, dL, relax, nf, cf.get("expect_feasible", True), feas))
            if cf.get("expect_feasible", True):
                check("explicit configuration %s is chart-feasible (certified, %d branches)" % (cf["name"], nf), nf >= 1)
            else:
                check("explicit configuration %s is certified INFEASIBLE in all 128 branches" % cf["name"],
                      nf == 0 and certified_infeasible(z, dL, relax))
    else:
        check("genuine_configs.json present", False)
    # every certified claim must be consistent with every certified-feasible configuration
    for name, z, dL, relax, nf, expf, feas in genuine:
        if nf == 0 or relax:
            continue
        dz = zinf(z)
        for nm, s in summary.items():
            if not nm.startswith(("fixed_side", "side_growth")):
                continue
            dmax, eps = Fraction(s["delta_max"]), Fraction(s["eps"])
            inside = 0 < dz <= dmax
            excluded = inside and dL <= eps * dz
            check("claim %s does not exclude the certified-feasible configuration %s (|z|=%.3g, dL=%.3g)" % (
                nm, name, float(dz), float(dL)), not excluded)

    # ---------------- negative controls (each must be REJECTED) ----------------
    NEG = []

    def neg(name, fn):
        try:
            fn()
            NEG.append((name, False))
            say("  NEGATIVE CONTROL NOT REJECTED: " + name)
        except Reject as e:
            NEG.append((name, True))
            say("  neg. control rejected: %s  (%s)" % (name, str(e)[:120]))

    fixed_d = json.load(open(bp))
    for C in fixed_d["classes"]:
        C["_key"] = (os.path.basename(bp), C["index"])
    sg_path = os.path.join(HERE, "bootstrap_eps6741_1000000_d1_200.json")
    sg_d = json.load(open(sg_path)) if os.path.exists(sg_path) else None
    if sg_d:
        for C in sg_d["classes"]:
            C["_key"] = (os.path.basename(sg_path), C["index"])

    def run_one(C, delta, eps, rcap, drop=()):
        ok, mb, sw = replay_class(C, delta, eps, rcap, drop_rows=drop)
        if not ok:
            raise Reject("replay failed, max beta %.4f" % mb)

    c0 = fixed_d["classes"][0]
    neg("fixed-side cert with eps tampered to 0.0136 (> c_B')", lambda: run_one(c0, Fraction(1, 125), Fraction(136, 10000), Fraction(1, 125)))
    if sg_d:
        c5 = sg_d["classes"][5]
        neg("side-growth cert (class 5) with eps tampered to 0.0136 (> c_B')",
            lambda: run_one(c5, Fraction(1, 200), Fraction(136, 10000), Fraction(1, 200)))
        neg("side-growth cert (class 5) with delta tampered to 1/100 (own Hessian bounds at r = 1/100)",
            lambda: run_one(c5, Fraction(1, 100), Fraction(6741, 10 ** 6), Fraction(1, 100)))
    neg("fixed-side cert (class 0) with delta tampered to 17/1000 (own Hessian bounds at 17/1000)",
        lambda: run_one(c0, Fraction(17, 1000), Fraction(0), Fraction(17, 1000)))
    neg("fixed-side cert with delta beyond the SAT radius (1/50)",
        lambda: check_bootstrap(bp, tamper=lambda de, ep, rc, d: (Fraction(1, 50), ep, Fraction(1, 50), d)))

    def neg_lam():
        C = json.loads(json.dumps(c0))
        C.pop("_key", None)
        nmod = 0
        for ce in C["certs"]:
            for lam in ce["lams"]:
                if lam["Lam"]:
                    k0 = next(iter(lam["Lam"]))
                    lam["Lam"][k0] = str(-int(lam["Lam"][k0]))
                    nmod += 1
        assert nmod > 0
        run_one(C, Fraction(1, 125), Fraction(0), Fraction(1, 125))
    neg("multipliers with negative entries", neg_lam)

    def neg_drop(row):
        return lambda: run_one(c0, Fraction(1, 125), Fraction(0), Fraction(1, 125), drop=(row,))
    neg("certificate on chart Bp-noS4 (strut S4 removed, lam_S4 := 0)", neg_drop("strut:8:3:16:1"))
    neg("certificate on chart Bp-noS13 (strut S13 removed)", neg_drop("strut:3:3:12:1"))
    neg("certificate on chart Bp-noshelf (midpoint shelf row removed)", neg_drop("shelfmid:6"))

    p2 = os.path.join(HERE, "bootstrap_2s_eps6741_1000000_d1_125.json")
    if os.path.exists(p2):
        d2s = json.load(open(p2))
        c2_5 = d2s["classes"][5]

        def run2(C, delta, eps, rcap, drop=()):
            ok, mb, sw = replay_class2(C, delta, eps, rcap, drop_rows=drop)
            if not ok:
                raise Reject("two-sided replay failed, max beta %.4f" % mb)
        neg("two-sided cert (class 5) with eps tampered to 0.0136 (> c_B')",
            lambda: run2(c2_5, Fraction(1, 125), Fraction(136, 10000), Fraction(1, 125)))
        neg("two-sided cert (class 5) on the relaxed chart without S4",
            lambda: run2(c2_5, Fraction(1, 125), Fraction(6741, 10 ** 6), Fraction(1, 125), drop=("strut:8:3:16:1",)))
        neg("two-sided cert (class 5) on the relaxed chart without the midpoint shelf row",
            lambda: run2(c2_5, Fraction(1, 125), Fraction(6741, 10 ** 6), Fraction(1, 125), drop=("shelfmid:6",)))

    def neg_member():
        C = json.loads(json.dumps(c0))
        C.pop("_key", None)
        # replace the midpoint row by the refuted vertex row shelf:6:2 in one member branch
        mr = C["member_rows"][0]
        mr[mr.index("shelfmid:6")] = "shelf:6:2"
        class_rows_check(C)
    neg("member branch with the refuted vertex shelf row instead of the midpoint row", neg_member)

    def neg_cover():
        d2 = json.loads(json.dumps(fixed_d))
        d2["classes"] = d2["classes"][:-1]
        tmp = os.path.join(HERE, "_neg_cover.json")
        json.dump(d2, open(tmp, "w"))
        try:
            check_bootstrap(tmp)
        finally:
            os.remove(tmp)
    if not quick:
        neg("fixed-side certificate with one class (4 raw branches) missing", neg_cover)

    def neg_face():
        (rho, ci, face), rcap = check_face_fixed(fp, bp)
        if rho < Fraction(12333, 10 ** 7) * Fraction(101, 100):
            raise Reject("claimed face radius x1.01 not reached (own %.8f)" % rho)
    neg("face-LP fixed-side radius claimed x1.01", neg_face)

    # configurations: tampered claims that would exclude a certified-feasible configuration are rejected
    def classes_with(dcert, feas):
        fs = set(feas)
        return [C for C in dcert["classes"] if any(frozenset(m) in fs for m in C["member_rows"])]

    def all_fail(cls, delta, eps, rcap, drop=()):
        nf_ = 0
        for C in cls:
            ok, mb, sw = replay_class(C, delta, eps, rcap, drop_rows=drop)
            nf_ += (not ok)
        if cls and nf_ == len(cls):
            raise Reject("replay failed in all %d classes containing a feasible branch" % len(cls))

    for name, z, dL, relax, nf, expf, feas in genuine:
        if nf == 0:
            continue
        dz = zinf(z)
        if relax:
            # a feasible configuration of the RELAXED chart at side < U: the B' certificate on that chart must fail
            if dL < 0 and 0 < dz <= Fraction(1, 125):
                cls = classes_with(fixed_d, feas)
                neg("B' fixed-side certificate on the relaxed chart (without %s) that contains the feasible configuration "
                    "%s at side U%+.2e, |z|=%.2e (%d classes)" % (",".join(relax), name, float(dL), float(dz), len(cls)),
                    lambda cls=cls, relax=relax: all_fail(cls, Fraction(1, 125), Fraction(0), Fraction(1, 125), relax))
            continue
        if 0 < dz <= Fraction(1, 200) and sg_d is not None:
            epsbad = (dL / dz) * Fraction(101, 100)
            cls = classes_with(sg_d, feas)
            neg("side-growth claim with eps = 1.01 dL/|z| (= %.6f) at the feasible configuration %s (%d classes)" % (
                float(epsbad), name, len(cls)),
                lambda cls=cls, epsbad=epsbad: all_fail(cls, Fraction(1, 200), epsbad, Fraction(1, 200)))
            if dL > 0 and dz <= Fraction(1, 125):
                cls0 = classes_with(fixed_d, feas)
                neg("fixed-side style claim 'dL > (dL/|z|) |z|' (eps = 1.01 dL/|z|, delta 1/125) at %s" % name,
                    lambda cls=cls0, epsbad=epsbad: all_fail(cls, Fraction(1, 125), epsbad, Fraction(1, 125)))

    nneg = len(NEG)
    nrej = sum(1 for _, r in NEG if r)
    check("all negative controls rejected (%d/%d)" % (nrej, nneg), nrej == nneg and nneg >= 10)
    summary["negative_controls"] = [[n_, r_] for n_, r_ in NEG]
    summary["checks"] = NCHK[0]
    summary["failures"] = NCHK[1]
    summary["time_s"] = round(time.time() - T_START, 1)
    json.dump(dict(summary=summary, log=LOG), open(os.path.join(HERE, "check_a2_result.json"), "w"), indent=1, default=str)
    say("CHECKER: %d checks, %d failures, negative controls rejected %d/%d, %.0fs" % (
        NCHK[0], NCHK[1], nrej, nneg, time.time() - T_START))
    sys.exit(0 if NCHK[1] == 0 else 1)
