"""INDEPENDENT checker for the A-M1' zero-cone certificates of the CORRECTED chart B' and the E1 data.
Chart B' = A1's chart B with the two vertex shelf rows y(P_{6,2})>=1, y(P_{6,3})>=1 replaced by the single
MIDPOINT shelf row y(M_6) - 1 = y_6 - cos(th_6)/2 - 1 >= 0 (M_6 = a_6 - v_6/2; A4 Lemma 5.1).
Generated from a1-exact-cones/check_certs.py by make_checker.py (asserted replacements).

Does NOT import kfield.py / chart.py / cones.py.  Own K arithmetic (gmpy2 mpq, reduction mod monic P_t),
own geometry and gradients, own contact inventory (exact zero tests), own chart construction from the
chart specification (CHART.md), own selection enumeration and derivative-distinct grouping,
own sign test (exact rational interval Horner on a bisection-refined isolating interval of t0),
own rank test (determinant of the stored basis rows over F_p, t -> root of P_t mod p).
Negative controls are run at the end; each must be REJECTED.
Exit code 0 iff every check passes and every negative control is rejected.
Usage: check_certs_Bprime.py [e1_exact.json] [certs_Bprime.json] [cones_extra_Bprime.json] [moduli_Bprime.json]
       [rows_exact_Bprime.json] [a1_orig/certs_B.json]"""
import sys, json, itertools, hashlib, time
from fractions import Fraction
import gmpy2
from gmpy2 import mpq, mpz
import random as _random
_RNG = _random.Random(20260925)

T0 = time.time()
E1F = sys.argv[1] if len(sys.argv) > 1 else "e1_exact.json"
CERTF = sys.argv[2] if len(sys.argv) > 2 else "certs_Bprime.json"
EXTRAF = sys.argv[3] if len(sys.argv) > 3 else "cones_extra_Bprime.json"

# P_t from SOLUTION_20260922_2045.tex eq (eq:Pt), descending
PT_TEX = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
PA = [mpq(c) for c in reversed(PT_TEX)]      # ascending, monic, PA[18] = 1
DG = 18
FAIL = []
NCHECK = [0]


def check(cond, msg):
    NCHECK[0] += 1
    if not cond:
        FAIL.append(msg)
        print("FAIL:", msg)
    return cond


# ---------------- K arithmetic (own) ----------------
def kparse(lst):
    v = [mpq(0)] * DG
    for i, s in enumerate(lst):
        if "/" in s:
            a, b = s.split("/")
            v[i] = mpq(int(a), int(b))
        else:
            v[i] = mpq(int(s))
    return v


def kconst(q):
    v = [mpq(0)] * DG
    v[0] = mpq(q)
    return v


def kadd(a, b): return [x + y for x, y in zip(a, b)]
def ksub(a, b): return [x - y for x, y in zip(a, b)]
def kneg(a): return [-x for x in a]
def kscal(a, q): return [x * q for x in a]
def kzero(a): return all(x == 0 for x in a)


def kmul(a, b):
    r = [mpq(0)] * (2 * DG - 1)
    for i, x in enumerate(a):
        if x == 0:
            continue
        for j, y in enumerate(b):
            if y != 0:
                r[i + j] += x * y
    for d in range(2 * DG - 2, DG - 1, -1):
        c = r[d]
        if c != 0:
            for i in range(DG):
                r[d - DG + i] -= c * PA[i]
            r[d] = mpq(0)
    return r[:DG]


def peval_exact(desc, x):
    r = mpq(0)
    for c in desc:
        r = r * x + c
    return r


# ---------------- t0: own isolating interval by bisection ----------------
class Root:
    def __init__(self):
        self.a, self.b = mpq(3, 8), mpq(1, 2)
        self.fa = peval_exact(PT_TEX, self.a)
        assert self.fa != 0 and peval_exact(PT_TEX, self.b) != 0
        assert (self.fa < 0) != (peval_exact(PT_TEX, self.b) < 0)
        self.cache = {}

    def interval(self, bits):
        if bits in self.cache:
            return self.cache[bits]
        while self.b - self.a > mpq(1, 2 ** bits):
            m = (self.a + self.b) / 2
            fm = peval_exact(PT_TEX, m)
            assert fm != 0
            if (fm < 0) == (self.fa < 0):
                self.a, self.fa = m, fm
            else:
                self.b = m
        self.cache[bits] = (self.a, self.b)
        return self.a, self.b


ROOT = Root()


def ihorner(v, a, b):
    """exact rational interval enclosure of sum v_i t^i for t in [a,b], 0 < a < b"""
    lo = hi = mpq(0)
    for c in reversed(v):
        if lo >= 0:
            lo, hi = lo * a, hi * b
        elif hi <= 0:
            lo, hi = lo * b, hi * a
        else:
            lo, hi = lo * b, hi * b
        lo += c; hi += c
    return lo, hi


def ksign(v):
    if kzero(v):
        return 0
    for bits in (320, 640, 1280, 2560, 5120, 10240):
        a, b = ROOT.interval(bits)
        lo, hi = ihorner(v, a, b)
        if lo > 0:
            return 1
        if hi < 0:
            return -1
    raise RuntimeError("sign undecided")


def kfloat(v):
    a, b = ROOT.interval(320)
    lo, hi = ihorner(v, a, b)
    return float((lo + hi) / 2)


# ---------------- Sturm (own, Fractions) ----------------
def pdivmod_rem(n, d):
    n = n[:]
    while len(n) >= len(d) and any(n):
        if n[-1] == 0:
            n.pop(); continue
        f = n[-1] / d[-1]; sh = len(n) - len(d)
        for i in range(len(d)):
            n[sh + i] -= f * d[i]
        n.pop()
    while n and n[-1] == 0:
        n.pop()
    return n


def sturm_roots(desc, lo, hi):
    p = [Fraction(c) for c in reversed(desc)]
    dp = [i * p[i] for i in range(1, len(p))]
    seq = [p, dp]
    while True:
        r = pdivmod_rem(seq[-2], seq[-1])
        if not r:
            break
        seq.append([-x for x in r])
        if len(r) == 1:
            break
    def ev(q, x):
        s = Fraction(0)
        for c in reversed(q):
            s = s * x + c
        return s
    def ch(x):
        vals = [ev(q, x) for q in seq]
        vals = [v for v in vals if v != 0]
        return sum(1 for u, w in zip(vals, vals[1:]) if (u < 0) != (w < 0))
    return ch(Fraction(lo)) - ch(Fraction(hi))


# ================= 1. E1 data =================
E = json.load(open(E1F))
check(E["P_t_desc"] == PT_TEX, "P_t in e1_exact.json equals the tex polynomial")
import sympy
xs = sympy.symbols("x")
fac = sympy.factor_list(sympy.Poly(PT_TEX, xs))
check(len(fac[1]) == 1 and fac[1][0][1] == 1 and sympy.degree(fac[1][0][0], xs) == 18, "P_t irreducible (sympy)")
PL = E["P_L_desc"]
facL = sympy.factor_list(sympy.Poly(PL, xs))
check(len(facL[1]) == 1 and facL[1][0][1] == 1 and sympy.degree(facL[1][0][0], xs) == 18, "P_L irreducible (sympy)")
check(sturm_roots(PT_TEX, Fraction(3, 8), Fraction(1, 2)) == 1, "Sturm: exactly one root of P_t in (3/8,1/2]")
check(sturm_roots(PL, Fraction(46755, 10000), Fraction(46756, 10000)) == 1, "Sturm: exactly one root of P_L in (4.6755,4.6756]")
a_s, b_s = [mpq(*map(int, s.split("/"))) if "/" in s else mpq(int(s)) for s in E["t0_isolating_interval"]]
check(mpq(3, 8) < a_s < b_s < mpq(1, 2) and b_s - a_s < mpq(1, 10 ** 40), "stored t0 interval inside [3/8,1/2], width < 1e-40")
check((peval_exact(PT_TEX, a_s) < 0) != (peval_exact(PT_TEX, b_s) < 0), "stored t0 interval: P_t sign change")
cU, dU = [mpq(*map(int, s.split("/"))) for s in E["U_isolating_interval"]]
check((peval_exact(PL, cU) < 0) != (peval_exact(PL, dU) < 0) and dU - cU < mpq(1, 10 ** 40)
      and mpq(46755, 10000) < cU and dU < mpq(46756, 10000), "stored U interval: P_L sign change, width < 1e-40, inside [4.6755,4.6756]")
KL = kparse(E["K"]["L"])
# P_L(L) = 0 in K (Horner in K)
acc = kconst(0)
for cf in PL:
    acc = kadd(kmul(acc, KL), kconst(cf))
check(kzero(acc), "P_L(L) = 0 in K (own arithmetic)")
tt = kparse(E["K"]["t"])
check(kzero(ksub(kmul(KL, ksub(kadd(kconst(1), kscal(tt, 2)), kmul(tt, tt))), kmul(kadd(tt, kconst(1)), kadd(tt, kconst(5))))),
      "L (1 + 2t - t^2) = (t+1)(t+5) in K")
# L inside U interval
aa, bb = ROOT.interval(640)
lo, hi = ihorner(KL, aa, bb)
check(cU < lo and hi < dU, "L(t0) enclosure inside stored U interval")
SQ = []
TABLE = {0: (3.239486599606326, 3.388043433263363), 3: (1.648402309082320, 2.110524825272585), 4: (3.103965615584392, 2.095142707506070),
         5: (3.971327937947033, 2.704202155657518), 7: (1.430456380947585, 3.372493861493854), 8: (2.386951592092965, 2.796777149446197),
         13: (2.350052103955446, 1.390452908479199), 10: (2.328205267094266, 4.175530093604551), 15: (0.5, 2.613460132512564)}
for s in E["squares"]:
    X, Y, C, S = kparse(s["x"]), kparse(s["y"]), kparse(s["cos"]), kparse(s["sin"])
    check(kzero(ksub(kadd(kmul(C, C), kmul(S, S)), kconst(1))), "square %d: cos^2+sin^2 = 1" % s["i"])
    if s["i"] in TABLE:
        tx, ty = TABLE[s["i"]]
        check(abs(kfloat(X) - tx) < 1e-14 and abs(kfloat(Y) - ty) < 1e-14, "square %d centre matches tex table" % s["i"])
    SQ.append((X, Y, C, S))
cth = kfloat(SQ[0][2]); sth = kfloat(SQ[0][3])
check(abs(cth - 0.6401761924292661) < 1e-15 and abs(sth - 0.7682281188857690) < 1e-15, "block angle matches table")
check(abs(kfloat(SQ[7][2]) - 0.8025698828362463) < 1e-15, "theta7 matches table")
for i in (1, 2, 6, 9, 10, 11, 12, 14, 15, 16):
    check(kzero(SQ[i][3]) and kzero(ksub(SQ[i][2], kconst(1))), "square %d axis-parallel" % i)
# ---- recompute all coordinates from the tex formulas with own arithmetic (own inverse in K) ----
def kinv(a):
    """inverse in K by solving the 18x18 rational system (multiplication-by-a matrix) with own Gauss elimination"""
    cols = []
    e = kconst(1)
    Tt = [mpq(0)] * DG; Tt[1] = mpq(1)
    for j in range(DG):
        cols.append(kmul(a, e))       # a * t^j
        e = kmul(e, Tt)
    M = [[cols[j][i] for j in range(DG)] + [mpq(1) if i == 0 else mpq(0)] for i in range(DG)]
    for col in range(DG):
        piv = next(r for r in range(col, DG) if M[r][col] != 0)
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [x / pv for x in M[col]]
        for r in range(DG):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [x - f * y for x, y in zip(M[r], M[col])]
    return [M[i][DG] for i in range(DG)]


def kdiv(a, b): return kmul(a, kinv(b))


def kpolyt(desc, x):
    r = kconst(0)
    for cf in desc:
        r = kadd(kmul(r, x), kconst(cf))
    return r


tK = [mpq(0)] * DG; tK[1] = mpq(1)
one = kconst(1)
Wn = [-600151, -4615129, -14153279, -21798257, -47351642, -123731249, -115522594, 14421191, -89151527, 138987791,
      209111141, 188406773, -23764236, -94078031, -52665380, -8098075, 14926500, 3689786]
wK = kscal(kpolyt(Wn, tK), mpq(1, 4958176))
TT = kadd(kmul(tK, tK), one)                              # t^2 + 1
DD = ksub(ksub(kmul(tK, tK), kscal(tK, 2)), one)          # t^2 - 2t - 1
tm1tp1 = ksub(kmul(tK, tK), one)                          # (t-1)(t+1)
WW = kadd(kmul(wK, wK), one)
f_L = kdiv(kmul(kadd(tK, one), kadd(tK, kconst(5))), ksub(kadd(one, kscal(tK, 2)), kmul(tK, tK)))
f_c = kdiv(ksub(one, kmul(tK, tK)), TT); f_s = kdiv(kscal(tK, 2), TT)
f_c7 = kdiv(ksub(one, kmul(wK, wK)), WW); f_s7 = kdiv(kscal(wK, 2), WW)
T2D2 = kscal(kmul(kmul(TT, TT), DD), 2)
def P6(d): return kpolyt(d, tK)
F = {}
F["x3"] = kdiv(P6([1, -12, -9, 0, -13, -4, -3]), T2D2)
F["y3"] = kneg(kdiv(P6([1, 12, -9, 16, 11, 4, 5]), T2D2))
F["x8"] = kneg(kdiv(P6([1, 4, 7, 24, 11, 4, 5]), T2D2))
F["y8"] = kdiv(P6([1, -8, -13, -16, -5, -8, -7]), T2D2)
T3D2 = kscal(kmul(kmul(kmul(TT, TT), TT), DD), 2)
F["x0"] = kneg(kdiv(P6([3, 0, -8, 56, 30, 32, 16, 8, 7]), T3D2))
F["y0"] = kdiv(P6([1, 4, -36, -36, -18, -20, -20, -12, -7]), T3D2)
F["x5"] = kneg(kdiv(P6([1, 16, 10, 8, 9]), kscal(kmul(TT, DD), 2)))
F["y5"] = kdiv(P6([3, 2, 5]), kscal(TT, 2))
F["x13"] = kdiv(P6([151, -1052, -2151, 0, -2651, -948, -349]), kscal(kmul(kmul(TT, TT), DD), 250))
F["y13"] = kdiv(P6([125, -2052, 979, -2000, -1521, 52, -375]), kscal(kmul(kmul(TT, TT), DD), 250))
F["x4"] = kneg(kdiv(P6([21, 8, 379, 600, 479, 192, 121]), kscal(kmul(kmul(TT, TT), DD), 50)))
F["y4"] = kdiv(P6([75, -308, -359, -400, -159, -92, -125]), kscal(kmul(kmul(TT, TT), DD), 50))
F["y15"] = kneg(kdiv(P6([1, 14, 6, -6, -7]), kscal(kmul(tm1tp1, DD), 2)))
F["x10"] = kdiv(P6([2, 7, 2, 3]), kscal(TT, 2))
def tw(i, j):
    r = one
    for _ in range(i):
        r = kmul(r, tK)
    for _ in range(j):
        r = kmul(r, wK)
    return r
def poly_tw(terms):
    r = kconst(0)
    for (i, j, co) in terms:
        r = kadd(r, kscal(tw(i, j), co))
    return r
F["x7"] = kdiv(poly_tw([(2, 4, 1), (2, 3, -6), (2, 2, 4), (2, 1, 10), (2, 0, 3), (0, 4, -1), (0, 3, -2), (0, 2, -4), (0, 1, -2), (0, 0, -3)]),
               kscal(kmul(tm1tp1, kmul(WW, WW)), 2))
F["y7"] = kneg(kdiv(poly_tw([(4, 4, 3), (4, 3, -2), (4, 2, -8), (4, 1, -2), (4, 0, 5), (3, 4, 10), (3, 3, 4), (3, 2, 48), (3, 1, 4), (3, 0, 6),
                             (2, 4, 6), (2, 3, 4), (2, 2, 24), (2, 1, 4), (2, 0, 2), (1, 4, -10), (1, 3, -4), (1, 2, -16), (1, 1, -4), (1, 0, -6),
                             (0, 4, -9), (0, 3, -2), (0, 2, -16), (0, 1, -2), (0, 0, -7)]), kscal(kmul(kmul(tm1tp1, kmul(WW, WW)), DD), 2)))
hK = kconst(mpq(1, 2)); h3K = kconst(mpq(3, 2)); zK = kconst(0)
EXPECT = {0: (F["x0"], F["y0"], f_c, f_s), 1: (hK, ksub(f_L, hK), one, zK), 2: (hK, hK, one, zK), 3: (F["x3"], F["y3"], f_c, f_s),
          4: (F["x4"], F["y4"], f_c, f_s), 5: (F["x5"], F["y5"], f_c, f_s), 6: (hK, h3K, one, zK), 7: (F["x7"], F["y7"], f_c7, f_s7),
          8: (F["x8"], F["y8"], f_c, f_s), 9: (h3K, hK, one, zK), 10: (F["x10"], ksub(f_L, hK), one, zK), 11: (ksub(f_L, hK), hK, one, zK),
          12: (ksub(f_L, h3K), hK, one, zK), 13: (F["x13"], F["y13"], f_c, f_s), 14: (ksub(f_L, hK), ksub(f_L, hK), one, zK),
          15: (hK, F["y15"], one, zK), 16: (ksub(f_L, hK), h3K, one, zK)}
check(kzero(ksub(f_L, KL)), "stored L equals (t+1)(t+5)/(1+2t-t^2) recomputed from the tex")
nsq_ok = 0
for i in range(17):
    ok = all(kzero(ksub(EXPECT[i][c_], SQ[i][c_])) for c_ in range(4))
    nsq_ok += ok
    check(ok, "square %d: stored (x,y,cos,sin) equal the tex formulas recomputed with own arithmetic" % i)
print("E1 coordinates recomputed from the tex formulas (own K arithmetic, own inverse): %d / 17 squares identical" % nsq_ok)

H = mpq(1, 2)
EPS = [(1, 1), (-1, 1), (-1, -1), (1, -1)]


def V(i, k):
    X, Y, C, S = SQ[i]; e1, e2 = EPS[k]
    return (kadd(X, kscal(ksub(kscal(C, e1), kscal(S, e2)), H)), kadd(Y, kscal(kadd(kscal(S, e1), kscal(C, e2)), H)))


def NRM(i, m):
    X, Y, C, S = SQ[i]
    return [(C, S), (kneg(S), C), (kneg(C), kneg(S)), (S, kneg(C))][m]


VERT = {(i, k): V(i, k) for i in range(17) for k in range(4)}


def lineval(o, m, q, k, off):
    n = NRM(o, m); P = VERT[(q, k)]
    return ksub(kadd(kmul(n[0], ksub(P[0], SQ[o][0])), kmul(n[1], ksub(P[1], SQ[o][1]))), kconst(off))


def wallval(i, k, w):
    P = VERT[(i, k)]
    return {"x>=0": P[0], "y>=0": P[1], "x<=L": ksub(KL, P[0]), "y<=L": ksub(KL, P[1])}[w]


def rowval(spec):
    t = spec[0]
    if t == "wall":
        return wallval(spec[1], spec[2], spec[3])
    if t == "pair":
        return lineval(spec[1], spec[2], spec[3], spec[4], H)
    if t == "strut":
        return lineval(spec[1], spec[2], spec[3], spec[4], mpq(3, 2))
    if t == "shelf":
        return ksub(VERT[(spec[1], spec[2])][1], kconst(1))
    if t == "shelfmid":
        return ksub(MID(spec[1])[1], kconst(1))
    raise ValueError(spec)


def MID(i):
    """own midpoint of edge 3 of square i: a_i - v_i/2 with v_i = (-S, C), i.e. (x + S/2, y - C/2)"""
    X, Y, C, S = SQ[i]
    return (kadd(X, kscal(S, H)), ksub(Y, kscal(C, H)))


# ================= 2a. full inventory of E1 (all 17 squares) vs inventory.json =================
INVF = "inventory.json"
try:
    INV = json.load(open(INVF))
except FileNotFoundError:
    INV = None
if INV is not None:
    def frac_of(s):
        return mpq(*map(int, s.split("/"))) if "/" in s else mpq(int(s))
    allw = []
    wmin_ok = True
    wlb = frac_of(INV["min_positive_wall_margin_lower"])
    for i in range(17):
        for k in range(4):
            for w in ("x>=0", "y>=0", "x<=L", "y<=L"):
                g = wallval(i, k, w)
                if kzero(g):
                    allw.append([i, k, w])
                elif ksign(ksub(g, kconst(wlb))) < 0 or wlb <= 0:
                    wmin_ok = False
    check(sorted(map(tuple, allw)) == sorted(map(tuple, INV["wall_zeros"])) and len(allw) == 29, "full inventory: 29 wall zeros as stored")
    check(wmin_ok, "full inventory: every nonzero wall value >= stored lower bound %s" % INV["min_positive_wall_margin_lower"])
    stored_pairs = {tuple(p["pair"]): p for p in INV["contact_pairs"]}
    stored_gaps = {tuple(p["pair"]): frac_of(p["gap_lower"]) for p in INV["inactive_pairs"]}
    ncont = ngap_ok = nnt_ok = 0
    for i, j in itertools.combinations(range(17), 2):
        sgs = {}
        for (o, q) in ((i, j), (j, i)):
            for m in range(4):
                sgs[(o, m, q)] = [ksign(lineval(o, m, q, k, H)) for k in range(4)]
        strict = [key for key, sg in sgs.items() if min(sg) > 0]
        tight = sorted((key[0], key[1], key[2], tuple(k for k in range(4) if sg[k] == 0)) for key, sg in sgs.items() if min(sg) == 0)
        if strict:
            gl = stored_gaps.get((i, j))
            ok = gl is not None and gl > 0 and any(all(ksign(ksub(lineval(o, m, q, k, H), kconst(gl))) >= 0 for k in range(4)) for (o, m, q) in strict)
            ngap_ok += ok
            check(ok, "inactive pair %d,%d: gap >= stored lower bound > 0" % (i, j))
        else:
            ncont += 1
            sp = stored_pairs.get((i, j))
            ok = sp is not None and tight == sorted((b["owner"], b["edge"], b["other"], tuple(b["zverts"])) for b in sp["tight_lines"])
            check(ok, "contact pair %d,%d: tight lines as stored" % (i, j))
            # non-tight lines: stored upper bounds on the most negative vertex value
            for nt in sp["nontight_closest"] if sp else []:
                o, m = nt["owner"], nt["edge"]; q = j if o == i else i
                ub = frac_of(nt["min_g_upper"])
                okn = any(ksign(ksub(kconst(ub), lineval(o, m, q, k, H))) >= 0 for k in range(4)) and ub < 0
                nnt_ok += okn
                check(okn, "contact pair %d,%d non-tight line (%d,%d): some vertex value <= stored bound %s < 0" % (i, j, o, m, nt["min_g_upper"]))
    check(ncont == 22 and ngap_ok == 114, "full inventory: 22 contact pairs, 114 inactive pairs with verified gap bounds")
    print("full inventory re-derived: wall zeros %d, contact pairs %d, inactive gap bounds verified %d/114, non-tight bounds verified %d"
          % (len(allw), ncont, ngap_ok, nnt_ok))


# ================= 2. own inventory on the chart squares =================
R13 = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
walls = []
for i in R13:
    for k in range(4):
        for w in ("x>=0", "y>=0", "x<=L", "y<=L"):
            g = wallval(i, k, w)
            sg = ksign(g)
            check(sg >= 0, "wall constraint satisfied %d %d %s" % (i, k, w))
            if sg == 0:
                walls.append(("wall", i, k, w))
pairs = {}
for i, j in itertools.combinations(R13, 2):
    lines = []
    strict = False
    for (o, q) in ((i, j), (j, i)):
        for m in range(4):
            sg = [ksign(lineval(o, m, q, k, H)) for k in range(4)]
            if min(sg) > 0:
                strict = True
            if min(sg) == 0:
                lines.append((o, m, q, [k for k in range(4) if sg[k] == 0]))
    if strict:
        continue
    check(len(lines) > 0, "pair %d,%d separated" % (i, j))
    pairs[(i, j)] = lines
check(len(walls) == 23, "chart B: 23 wall zeros on R13 (found %d)" % len(walls))
check(len(pairs) == 15, "chart B: 15 contact pairs inside R13 (found %d)" % len(pairs))
STR = [("strut", 8, 3, 16, 1), ("strut", 3, 3, 12, 1)]
SHF = [("shelfmid", 6)]
for s in STR:
    check(kzero(lineval(s[1], s[2], s[3], s[4], mpq(3, 2))), "strut row %s vanishes at E1" % (s,))
check(kzero(rowval(("shelfmid", 6))), "midpoint shelf row y6 - cos(th6)/2 - 1 vanishes at E1")
check(kzero(ksub(MID(6)[1], kscal(kadd(VERT[(6, 2)][1], VERT[(6, 3)][1]), H))) and
      kzero(ksub(MID(6)[0], kscal(kadd(VERT[(6, 2)][0], VERT[(6, 3)][0]), H))),
      "own M_6 = a_6 - v_6/2 equals (P_{6,2} + P_{6,3})/2 (midpoint of edge 3)")
check(kzero(SQ[6][3]) and kzero(ksub(SQ[6][2], kconst(1))) and kzero(ksub(SQ[6][1], kconst(mpq(3, 2)))),
      "square 6 axis-parallel at height 3/2 in E1")

VARS = [(i, c) for i in R13 for c in "xyt"]
VI = {v: n for n, v in enumerate(VARS)}


def grad(spec):
    """own gradient: dict var-index -> K, plus dL flag"""
    g = {}
    def put(i, c, val):
        if kzero(val):
            return
        key = (i, c)
        g[key] = kadd(g[key], val) if key in g else val
    t = spec[0]; dL = 0
    if t == "wall":
        _, i, k, w = spec
        Px, Py = VERT[(i, k)]; rx, ry = ksub(Px, SQ[i][0]), ksub(Py, SQ[i][1])
        if w == "x>=0":
            put(i, "x", kconst(1)); put(i, "t", kneg(ry))
        elif w == "y>=0":
            put(i, "y", kconst(1)); put(i, "t", rx)
        elif w == "x<=L":
            put(i, "x", kconst(-1)); put(i, "t", ry); dL = 1
        else:
            put(i, "y", kconst(-1)); put(i, "t", kneg(rx)); dL = 1
    elif t in ("pair", "strut"):
        _, o, m, q, k = spec
        nx, ny = NRM(o, m); Px, Py = VERT[(q, k)]
        put(q, "x", nx); put(q, "y", ny); put(o, "x", kneg(nx)); put(o, "y", kneg(ny))
        put(q, "t", kadd(kneg(kmul(nx, ksub(Py, SQ[q][1]))), kmul(ny, ksub(Px, SQ[q][0]))))
        put(o, "t", kadd(kneg(kmul(ny, ksub(Px, SQ[o][0]))), kmul(nx, ksub(Py, SQ[o][1]))))
    elif t == "shelf":
        _, i, k = spec
        Px, Py = VERT[(i, k)]
        put(i, "y", kconst(1)); put(i, "t", ksub(Px, SQ[i][0]))
    elif t == "shelfmid":
        # g = y_i - cos(th_i)/2 - 1:  dg/dy_i = 1,  dg/dth_i = sin(th_i)/2 = x(M_i) - x_i
        _, i = spec
        put(i, "y", kconst(1)); put(i, "t", kscal(SQ[i][3], mpq(1, 2)))
    g = {kk: v for kk, v in g.items() if not kzero(v)}
    return g, dL


fixed = walls + STR + SHF
multi = []
for p in sorted(pairs):
    opts = [[("pair", o, m, q, k) for k in zs] for (o, m, q, zs) in pairs[p]]
    if len(opts) == 1:
        fixed += opts[0]
    else:
        multi.append((p, opts))
GR = {}


def G(spec):
    if spec not in GR:
        GR[spec] = grad(spec)
    return GR[spec]


def signature(rows):
    out = []
    for r in rows:
        g, dL = G(r)
        out.append((dL,) + tuple(sorted((kk, tuple(str(x) for x in v)) for kk, v in g.items())))
    return tuple(sorted(out))


groups = {}
nraw = 0
for sel in itertools.product(*[range(len(o)) for _, o in multi]):
    rows = list(fixed)
    for (p, opts), b in zip(multi, sel):
        rows += opts[b]
    nraw += 1
    groups.setdefault(signature(rows), []).append(rows)
print("own enumeration: raw selections", nraw, "derivative-distinct", len(groups), "multi pairs", [(p, len(o)) for p, o in multi])


# ================= 3. certificates =================
def parse_spec(s):
    f = s.split(":")
    if f[0] == "wall":
        return ("wall", int(f[1]), int(f[2]), f[3])
    if f[0] in ("pair", "strut"):
        return (f[0], int(f[1]), int(f[2]), int(f[3]), int(f[4]))
    if f[0] == "shelfmid":
        return ("shelfmid", int(f[1]))
    return ("shelf", int(f[1]), int(f[2]))


PRIMES = []


def find_primes(count=3, start=1000003):
    p = start
    while len(PRIMES) < count:
        p = int(gmpy2.next_prime(p))
        # roots of P_t mod p by brute force over a small search is too slow for big p: use polynomial gcd
        r = root_mod_p(p)
        if r is not None:
            assert peval_exact(PT_TEX, mpq(r)) % p == 0 if False else sum(int(c) * pow(r, 18 - i, p) for i, c in enumerate(PT_TEX)) % p == 0
            PRIMES.append((p, r))


def polmod_p(a, m, p):
    """a mod m over F_p, lists ascending ints"""
    a = [x % p for x in a]
    inv = pow(m[-1], -1, p)
    while len(a) >= len(m):
        c = a[-1] * inv % p
        if c:
            sh = len(a) - len(m)
            for i in range(len(m)):
                a[sh + i] = (a[sh + i] - c * m[i]) % p
        a.pop()
    while a and a[-1] == 0:
        a.pop()
    return a


def polmul_p(a, b, p):
    r = [0] * (len(a) + len(b) - 1) if a and b else []
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] = (r[i + j] + x * y) % p
    return r


def _strip(a, p):
    a = [x % p for x in a]
    while a and a[-1] == 0:
        a.pop()
    return a


def polgcd_p(a, b, p):
    a, b = _strip(a, p), _strip(b, p)
    while b:
        a, b = b, _strip(polmod_p(a, b, p), p)
    return a


def root_mod_p(p):
    Pm = [int(c) % p for c in reversed(PT_TEX)]
    # x^p mod P
    res = [1]; base = [0, 1]; e = p
    while e:
        if e & 1:
            res = polmod_p(polmul_p(res, base, p), Pm, p)
        base = polmod_p(polmul_p(base, base, p), Pm, p)
        e >>= 1
    xp_minus_x = res + [0] * max(0, 2 - len(res))
    xp_minus_x[1] = (xp_minus_x[1] - 1) % p
    g = polgcd_p(Pm, xp_minus_x, p)
    if len(g) == 2:           # exactly one root: linear gcd
        return (-g[0]) * pow(g[1], -1, p) % p
    if len(g) > 2:
        # equal-degree splitting is not needed: try small brute force on the gcd's roots via random shifts
        for _ in range(64):
            aa = _RNG.randrange(p)
            h = [1]; base = [aa, 1]; e = (p - 1) // 2
            while e:
                if e & 1:
                    h = polmod_p(polmul_p(h, base, p), g, p)
                base = polmod_p(polmul_p(base, base, p), g, p)
                e >>= 1
            h = h + [0] * max(0, 1 - len(h))
            h[0] = (h[0] - 1) % p
            f = polgcd_p(g, [x % p for x in h], p)
            if len(f) == 2:
                return (-f[0]) * pow(f[1], -1, p) % p
    return None


def kmod(v, p, r):
    s = 0
    for i, c in enumerate(v):
        if c != 0:
            num, den = int(c.numerator), int(c.denominator)
            if den % p == 0:
                return None
            s = (s + num * pow(den, -1, p) * pow(r, i, p)) % p
    return s


def det_mod(M, p):
    M = [row[:] for row in M]; n = len(M); d = 1
    for c in range(n):
        piv = next((r for r in range(c, n) if M[r][c] % p), None)
        if piv is None:
            return 0
        if piv != c:
            M[c], M[piv] = M[piv], M[c]; d = -d
        d = d * M[c][c] % p
        inv = pow(M[c][c], -1, p)
        for r in range(c + 1, n):
            f = M[r][c] * inv % p
            if f:
                for cc in range(c, n):
                    M[r][cc] = (M[r][cc] - f * M[c][cc]) % p
    return d % p


def rank_full(rows, basis, cols=None, skip=()):
    """True if the minor (rows 'basis' x columns 'cols') is square with nonzero determinant over F_p for some p
    (=> nonzero in K, hence those rows have full column rank on 'cols').  Entries in columns 'skip' are ignored
    ONLY if the caller has verified separately that they vanish."""
    cols = VARS if cols is None else cols
    cidx = {v: n for n, v in enumerate(cols)}
    if len(basis) != len(cols) or len(set(basis)) != len(basis):
        return False
    for (p, r) in PRIMES:
        M = []
        ok = True
        for b in basis:
            g, _ = G(rows[b])
            row = [0] * len(cols)
            for kk, v in g.items():
                if kk not in cidx:
                    if kk in skip:
                        continue
                    ok = False; break
                x = kmod(v, p, r)
                if x is None:
                    ok = False; break
                row[cidx[kk]] = x
            if not ok:
                break
            M.append(row)
        if ok and det_mod(M, p) != 0:
            return True
    return False


def verify_branch(rows, lam, basis, cmin=None):
    """returns (ok, details). rows: specs, lam: list of K (own), basis: row indices"""
    if len(rows) != len(lam):
        return False, "length mismatch"
    tot = {}
    sL = kconst(0)
    for r, lm in zip(rows, lam):
        g, dL = G(r)
        for kk, v in g.items():
            tot[kk] = kadd(tot[kk], kmul(v, lm)) if kk in tot else kmul(v, lm)
        if dL:
            sL = kadd(sL, lm)
    if not all(kzero(v) for v in tot.values()):
        return False, "A^T lam != 0"
    if any(ksign(lm) != 1 for lm in lam):
        return False, "lam not strictly positive"
    if ksign(sL) != 1:
        return False, "side sum not positive"
    if cmin is not None:
        cq = mpq(cmin.numerator, cmin.denominator)
        if any(ksign(ksub(lm, kscal(sL, cq))) != 1 for lm in lam):
            return False, "normalized multiplier bound fails"
    if not rank_full(rows, basis):
        return False, "rank not certified"
    return True, "ok"


find_primes(3)
print("primes with a root of P_t:", PRIMES)
C = json.load(open(CERTF))
check(C["chart"] == "Bp", "certificate file is for chart B' (Bp)")
check(all(("shelfmid:6" in b["rows"]) and not any(r_.startswith("shelf:") for r_ in b["rows"]) for b in C["branches"]),
      "every certificate uses the midpoint shelf row and no vertex shelf row")
check(C["n_raw"] == nraw and C["n_distinct"] == len(groups), "raw/distinct counts agree with own enumeration")
cert_by_sig = {}
for b in C["branches"]:
    rows = [parse_spec(s) for s in b["rows"]]
    cert_by_sig[signature(rows)] = (rows, b)
n_checked = n_passed = 0
n_raw_covered = 0
global_min = None
for sig, members in groups.items():
    n_checked += 1
    if sig not in cert_by_sig:
        check(False, "no certificate for a derivative-distinct branch")
        continue
    rows, b = cert_by_sig[sig]
    check(all(kzero(rowval(r)) for r in rows), "all stored rows vanish at E1 (branch %d)" % b["index"])
    lam = [kparse(x) for x in b["lam"]]
    cm = Fraction(str(b["min_norm_lower"])) if b.get("min_norm_lower") else None
    # use a rational floor of the claimed bound (12 digits) and certify lam_r >= cm * side_sum exactly
    cm = Fraction(int(cm * 10 ** 12), 10 ** 12) if cm is not None else None
    ok, why = verify_branch(rows, lam, b["basis"], cm)
    check(ok, "branch certificate %d: %s" % (b["index"], why))
    if ok:
        n_passed += 1
        n_raw_covered += len(members)
        global_min = cm if global_min is None else min(global_min, cm)
print("branches checked %d passed %d; raw selections covered %d / %d; certified min normalized multiplier >= %s"
      % (n_checked, n_passed, n_raw_covered, nraw, global_min))
check(n_passed == len(groups) and n_raw_covered == nraw, "all branches certified")

# ================= 4. extra: nonzero-cone directions (chart A, strut/shelf removed) =================
try:
    X = json.load(open(EXTRAF))
except FileNotFoundError:
    X = None
    print("no", EXTRAF, "- skipping extra checks")


# ================= 4b. first-order moduli (optional file moduli_B.json) =================
MODF = sys.argv[4] if len(sys.argv) > 4 else "moduli_Bprime.json"
try:
    MOD = json.load(open(MODF))
except FileNotFoundError:
    MOD = None
    print("no", MODF, "- skipping moduli checks")


def face_bound(rows, yd, i_var, sg):
    """own exact E = -sg z_i - sum_{k != i} |z_k|, z = A^T y (y rational dict row-index -> str)"""
    z = {}
    for rs, qs in yd.items():
        q = mpq(*map(int, qs.split("/"))) if "/" in qs else mpq(int(qs))
        g, _ = G(rows[int(rs)])
        for kk, v in g.items():
            z[kk] = kadd(z[kk], kscal(v, q)) if kk in z else kscal(v, q)
    E = kconst(0)
    for kk, v in z.items():
        if kk == i_var:
            E = ksub(E, kscal(v, sg))
        else:
            s_ = ksign(v)
            E = ksub(E, v) if s_ > 0 else (kadd(E, v) if s_ < 0 else E)
    return E


def verify_face(rows, ent, bound):
    i, sg = ent["face"]
    i_var = VARS[i]
    yd = ent["y"]
    ys = {int(r): (mpq(*map(int, q.split("/"))) if "/" in q else mpq(int(q))) for r, q in yd.items()}
    if any(v < 0 for v in ys.values()):
        return False
    isL = {n_: G(r)[1] == 1 for n_, r in enumerate(rows)}
    if ent["type"] in ("K", "F"):
        if sum(ys.values()) != 1:
            return False
        if ent["type"] == "F" and any(isL[r] for r in ys):
            return False
    else:
        if sum(v for r, v in ys.items() if isL[r]) != 1:
            return False
    E = face_bound(rows, yd, i_var, sg)
    if ent["type"] == "F":
        return ksign(E) > 0
    return ksign(ksub(E, kconst(bound))) >= 0


if MOD is not None:
    check(MOD["chart"] == "Bp", "moduli file is for chart B'")
    kap = Fraction(MOD["kappa_Bprime_lower"][0]); cB = Fraction(MOD["c_Bprime_lower"][0])
    kapq = mpq(int(kap * 10 ** 12), 10 ** 12); cBq = mpq(int(cB * 10 ** 12), 10 ** 12)
    nfaces = nf_ok = nbr_ok = 0
    mod_by_sig = {signature([parse_spec(s_) for s_ in b["rows"]]): b for b in MOD["branches"]}
    for sig in groups:
        b = mod_by_sig.get(sig)
        if b is None:
            check(False, "moduli: missing branch"); continue
        rows = [parse_spec(s_) for s_ in b["rows"]]
        okb = True
        for kind, bound in (("K", kapq), ("C", cBq)):
            faces = set()
            for ent in b[kind]:
                nfaces += 1
                faces.add(tuple(ent["face"]))
                ok = verify_face(rows, ent, bound) and (kind == "C" or ent["type"] == "K")
                nf_ok += ok
                okb = okb and ok
            okb = okb and faces == {(i_, s_) for i_ in range(len(VARS)) for s_ in (1, -1)}
        nbr_ok += okb
    check(nbr_ok == len(groups), "moduli: all branches: every face certified")
    print("moduli: faces checked %d, passed %d; branches %d/%d; kappa_B' >= %s, c_B' >= %s (fixed side / side growth, sup-norm)"
          % (nfaces, nf_ok, nbr_ok, len(groups), kapq, cBq))


# ================= 4c. exported exact rows (gradients + Hessians) for A2/A3/A4 =================
ROWSF = sys.argv[5] if len(sys.argv) > 5 else "rows_exact_Bprime.json"
try:
    RX = json.load(open(ROWSF))
except FileNotFoundError:
    RX = None


def own_hess(spec):
    H = {}
    def put(a, b, v):
        if kzero(v):
            return
        k = tuple(sorted([a, b]))
        H[k] = kadd(H[k], v) if k in H else v
    t = spec[0]
    if t == "wall":
        _, i, k, w = spec
        Px, Py = VERT[(i, k)]; rx, ry = ksub(Px, SQ[i][0]), ksub(Py, SQ[i][1])
        put((i, "t"), (i, "t"), {"x>=0": kneg(rx), "y>=0": kneg(ry), "x<=L": rx, "y<=L": ry}[w])
    elif t in ("pair", "strut"):
        _, o, m, q, k = spec
        nx, ny = NRM(o, m); Px, Py = VERT[(q, k)]
        jnx, jny = kneg(ny), nx                       # J n
        rqx, rqy = ksub(Px, SQ[q][0]), ksub(Py, SQ[q][1])
        rox, roy = ksub(Px, SQ[o][0]), ksub(Py, SQ[o][1])
        put((o, "t"), (o, "t"), kneg(kadd(kmul(nx, rox), kmul(ny, roy))))
        put((q, "t"), (q, "t"), kneg(kadd(kmul(nx, rqx), kmul(ny, rqy))))
        put((o, "t"), (q, "t"), kadd(kmul(jnx, kneg(rqy)), kmul(jny, rqx)))
        put((o, "t"), (q, "x"), jnx); put((o, "t"), (q, "y"), jny)
        put((o, "t"), (o, "x"), kneg(jnx)); put((o, "t"), (o, "y"), kneg(jny))
    elif t == "shelf":
        _, i, k = spec
        Py = VERT[(i, k)][1]
        put((i, "t"), (i, "t"), kneg(ksub(Py, SQ[i][1])))
    elif t == "shelfmid":
        # d2/dth2 (y_i - cos(th_i)/2) = cos(th_i)/2
        _, i = spec
        put((i, "t"), (i, "t"), kscal(SQ[i][2], mpq(1, 2)))
    return {kk: v for kk, v in H.items() if not kzero(v)}


RX_BAD = []
if RX is not None:
    check(RX.get("chart") == "Bp", "rows file is for chart B'")
    own_rowset = {spec_to for mem in groups.values() for rw in mem for spec_to in rw}
    check(set(RX["rows"]) == {":".join(str(x) for x in r_) for r_ in own_rowset} and len(RX["rows"]) == 63,
          "rows file lists exactly the 63 rows of the own chart-B' enumeration")
    nrx = nrx_ok = 0
    for sp_s, dat in RX["rows"].items():
        sp = parse_spec(sp_s)
        nrx += 1
        g, dL = G(sp)
        g_own = {"%d:%s" % kk: v for kk, v in g.items()}
        g_st = {kk: kparse(v) for kk, v in dat["grad"].items()}
        okg = set(g_own) == set(g_st) and all(kzero(ksub(g_own[kk], g_st[kk])) for kk in g_st) and dL == dat["dL"]
        h_own = {"%d:%s|%d:%s" % (a[0], a[1], b[0], b[1]): v for (a, b), v in own_hess(sp).items()}
        h_st = {kk: kparse(v) for kk, v in dat["hess"].items()}
        okh = set(h_own) == set(h_st) and all(kzero(ksub(h_own[kk], h_st[kk])) for kk in h_st)
        okv = kzero(rowval(sp))
        nrx_ok += okg and okh and okv
        check(okg and okh and okv, "exported row %s: value 0, gradient and Hessian equal own computation" % sp_s)
    print("exported rows (rows_exact_Bprime.json): %d / %d agree exactly with own value/gradient/Hessian" % (nrx_ok, nrx))
    check(nrx == nrx_ok == 63, "rows file: all 63 rows verified")
    # own second-order distinctness count (gradients + own Hessians) over all raw selections
    def sig2(rows):
        out = []
        for r in rows:
            g, dL = G(r)
            h = own_hess(r)
            out.append(((dL,) + tuple(sorted((kk, tuple(str(x) for x in v)) for kk, v in g.items())),
                        tuple(sorted((kk, tuple(str(x) for x in v)) for kk, v in h.items()))))
        return tuple(sorted(out))
    s2set = {sig2(rw) for mem in groups.values() for rw in mem}
    print("own second-order distinct branches: %d (first-order classes %d, raw %d)" % (len(s2set), len(groups), nraw))
    check(len(s2set) == 128 and len(groups) == 32 and nraw == 128, "branch counts 128 raw / 32 first-order / 128 second-order (own)")


def rows_entry_ok(sp_s, dat):
    sp = parse_spec(sp_s)
    g, dL = G(sp)
    g_own = {"%d:%s" % kk: v for kk, v in g.items()}
    g_st = {kk: kparse(v) for kk, v in dat["grad"].items()}
    okg = set(g_own) == set(g_st) and all(kzero(ksub(g_own[kk], g_st[kk])) for kk in g_st) and dL == dat["dL"]
    h_own = {"%d:%s|%d:%s" % (a[0], a[1], b[0], b[1]): v for (a, b), v in own_hess(sp).items()}
    h_st = {kk: kparse(v) for kk, v in dat["hess"].items()}
    okh = set(h_own) == set(h_st) and all(kzero(ksub(h_own[kk], h_st[kk])) for kk in h_st)
    return okg and okh and kzero(rowval(sp))


# ================= 5. negative controls (each must be REJECTED) =================
NC = []
sig0 = next(iter(groups))
rows0, b0 = cert_by_sig[sig0]
lam0 = [kparse(x) for x in b0["lam"]]
# NC-inv1: inflated inactive gap claim for (4,5) (true gap 0.0231613...) must be rejected
gl_bad = mpq(232, 10000)
acc45 = any(all(ksign(ksub(lineval(o, m, q, k, H), kconst(gl_bad))) >= 0 for k in range(4))
            for (o, q) in ((4, 5), (5, 4)) for m in range(4))
NC.append(("inflated gap bound (4,5) >= 0.0232", acc45))
# NC-inv2: inflated wall-margin claim 0.6 (true min positive margin 0.58328...) must be rejected
accw = all(kzero(wallval(i, k, w)) or ksign(ksub(wallval(i, k, w), kconst(mpq(6, 10)))) >= 0
           for i in range(17) for k in range(4) for w in ("x>=0", "y>=0", "x<=L", "y<=L"))
NC.append(("inflated wall margin bound 0.6", accw))
# NC-inv3: a non-contact pair declared as contact: (4,13) (gap exactly 3/125) must not have a tight line
acc413 = any(min(ksign(lineval(o, m, q, k, H)) for k in range(4)) == 0 for (o, q) in ((4, 13), (13, 4)) for m in range(4))
NC.append(("pair (4,13) claimed in contact", acc413))
# NC1 tampered lambda coefficient
lamT = [v[:] for v in lam0]; lamT[5][0] += mpq(1, 2 ** 80)
NC.append(("tampered lambda coefficient", verify_branch(rows0, lamT, b0["basis"])[0]))
# NC2 a row removed (strut S4) together with its multiplier
ix = rows0.index(("strut", 8, 3, 16, 1))
NC.append(("row S4 removed", verify_branch(rows0[:ix] + rows0[ix + 1:], lam0[:ix] + lam0[ix + 1:], [b if b < ix else b - 1 for b in b0["basis"] if b != ix])[0]))
# NC3 the midpoint shelf row removed (with its multiplier)
ix = rows0.index(("shelfmid", 6))
NC.append(("midpoint shelf row removed", verify_branch(rows0[:ix] + rows0[ix + 1:], lam0[:ix] + lam0[ix + 1:], [b if b < ix else b - 1 for b in b0["basis"] if b != ix])[0]))
# NC3b the midpoint row replaced by the REFUTED vertex row shelf:6:2 (same multiplier): gradient differs -> must fail
rowsV = list(rows0); rowsV[ix] = ("shelf", 6, 2)
NC.append(("midpoint row replaced by vertex row shelf:6:2", verify_branch(rowsV, lam0, b0["basis"])[0]))
rowsV = list(rows0); rowsV[ix] = ("shelf", 6, 3)
NC.append(("midpoint row replaced by vertex row shelf:6:3", verify_branch(rowsV, lam0, b0["basis"])[0]))
# NC4 negative multiplier (sign flipped on one entry, others rescaled is irrelevant: must fail)
lamN = [v[:] for v in lam0]; lamN[0] = kneg(lamN[0])
NC.append(("one multiplier negated", verify_branch(rows0, lamN, b0["basis"])[0]))
# NC5 rank control: basis with a duplicated row (singular minor)
bb = list(b0["basis"]); bb[1] = bb[0]
NC.append(("duplicated basis row (rank control)", rank_full(rows0, bb)))
# NC6 rank control on a genuinely singular matrix: replace a basis row by a row whose gradient is a copy
rowsD = list(rows0); rowsD[b0["basis"][2]] = rows0[b0["basis"][3]]
NC.append(("singular minor (copied gradient)", rank_full(rowsD, b0["basis"])))
# NC7 claimed multiplier bound too large (2 x the certified one) must fail
cm0 = Fraction(str(b0["min_norm_lower"]))
NC.append(("inflated multiplier bound (x2)", verify_branch(rows0, lam0, b0["basis"], cm0 * 2)[0]))
# NC8 certificate of one branch applied to a different branch's rows
sig1 = [s for s in groups if s != sig0][0]
rows1 = cert_by_sig[sig1][0]
NC.append(("certificate applied to another branch", verify_branch(rows1, lam0, b0["basis"])[0]))
CTL_OK = {}
if X is not None:
    # For each nonzero-cone control the stored exact direction v must satisfy A v >= 0 and v != 0,
    # so NO zero-cone certificate can exist for that system (verified with own arithmetic).
    seen_ctl = {}
    for ctl in X.get("nonzero_cone_controls", []):
        name = ctl["chart"]
        seen_ctl[name] = seen_ctl.get(name, 0) + 1
        vv = {}
        for kstr, val in ctl["direction"].items():
            sq_, cc_ = kstr.split(":")
            vv[(int(sq_), cc_)] = kparse(val)
        rowsC = [parse_spec(sp) for sp in ctl["rows"]]
        check(all(kzero(rowval(r)) for r in rowsC), "control %s rows vanish at E1" % name)
        removed = {"Bp-noS4": {("strut", 8, 3, 16, 1)}, "Bp-noS13": {("strut", 3, 3, 12, 1)},
                   "Bp-noshelf": {("shelfmid", 6)}}[name]
        check(any(sorted(rowsC) == sorted(r for r in rw if r not in removed) for mem in groups.values() for rw in mem),
              "control %s row set = (own chart-B branch) minus %s" % (name, sorted(removed)))
        okdir = any(not kzero(v) for v in vv.values())
        npos = 0
        for r in rowsC:
            g, _ = G(r)
            tot = kconst(0)
            for kk, v in g.items():
                if kk in vv:
                    tot = kadd(tot, kmul(v, vv[kk]))
            sg = ksign(tot)
            if sg < 0:
                okdir = False
            npos += sg > 0
        check(okdir and npos > 0, "control %s: stored exact direction v != 0 has A v >= 0 (rows with A v > 0: %d)" % (name, npos))
        CTL_OK[name] = CTL_OK.get(name, 0) + (okdir and npos > 0)
        if seen_ctl[name] == 1:
            # any zero-cone claim for that system must be rejected: reuse the chart-B stress on its rows
            lamC = [lam0[rows0.index(r)] if r in rows0 else kconst(1) for r in rowsC]
            basC = [n for n in range(min(len(rowsC), len(VARS)))]
            NC.append(("zero-cone claim for %s (chart-B stress reused)" % name, verify_branch(rowsC, lamC, basC)[0]))
    for name in seen_ctl:
        print("control %-10s exact nonzero cone directions verified in %d / %d branches" % (name, CTL_OK.get(name, 0), seen_ctl[name]))
        check(CTL_OK.get(name, 0) == seen_ctl[name] == 32, "control %s: all 32 branches have a verified nonzero cone direction" % name)
    # info charts: midpoint row replaced by ONE vertex row -> exact nonzero direction (verified, informational)
    INFO = {}
    for ent in X.get("info_single_vertex", []):
        name = ent["chart"]
        vrow = {"Bp-v2only": ("shelf", 6, 2), "Bp-v3only": ("shelf", 6, 3)}[name]
        rowsC = [parse_spec(sp) for sp in ent["rows"]]
        okrows = any(sorted(rowsC) == sorted([r for r in rw if r != ("shelfmid", 6)] + [vrow]) for mem in groups.values() for rw in mem)
        vv = {(int(k_.split(":")[0]), k_.split(":")[1]): kparse(val) for k_, val in ent["direction"].items()}
        okdir = any(not kzero(v) for v in vv.values())
        for r in rowsC:
            g, _ = G(r)
            tot = kconst(0)
            for kk, v in g.items():
                if kk in vv:
                    tot = kadd(tot, kmul(v, vv[kk]))
            if ksign(tot) < 0:
                okdir = False
        INFO[name] = INFO.get(name, 0) + (okdir and okrows)
    for name in sorted(INFO):
        print("info chart %-10s (midpoint row -> single vertex row): exact nonzero cone direction verified in %d branches" % (name, INFO[name]))
    check(all(INFO.get(nm, 0) == 32 for nm in ("Bp-v2only", "Bp-v3only")), "info charts: single vertex shelf row gives a nonzero cone in 32/32 branches (each)")
if MOD is not None:
    b0m = MOD["branches"][0]; rows0m = [parse_spec(s_) for s_ in b0m["rows"]]
    entK = [e for e in b0m["K"] if e["type"] == "K"][0]
    NC.append(("kappa face bound inflated x1.01", verify_face(rows0m, entK, mpq(int(Fraction(entK["E_lower"]) * 101 / 100 * 10 ** 15), 10 ** 15))))
    entT = dict(entK); yd = dict(entK["y"]); k0 = next(iter(yd)); q0 = Fraction(yd[k0]); yd[k0] = str(q0 * 2); entT["y"] = yd
    NC.append(("kappa certificate with unnormalized y", verify_face(rows0m, entT, mpq(0))))
    entC = [e for e in b0m["C"] if e["type"] == "C" and e["face"] == [VARS.index((7, "t")), 1]][0]
    NC.append(("side-growth bound at th7+ claimed 0.0135 (> true 0.0134820...)", verify_face(rows0m, entC, mpq(135, 10000))))
    NC.append(("kappa bound at th7+ claimed 0.00277 (> true 0.0027674910...)",
               verify_face(rows0m, [e for e in b0m["K"] if e["face"] == [VARS.index((7, "t")), 1]][0], mpq(277, 100000))))
if RX is not None:
    # tampered exported Hessian of the midpoint row (1/2 -> -1/2) and exported vertex-row gradient under the midpoint name
    dT = json.loads(json.dumps(RX["rows"]["shelfmid:6"])); dT["hess"]["6:t|6:t"] = ["-1/2"]
    NC.append(("rows file: midpoint Hessian tampered to -1/2", rows_entry_ok("shelfmid:6", dT)))
    dV = json.loads(json.dumps(RX["rows"]["shelfmid:6"])); dV["grad"]["6:t"] = ["-1/2"]
    NC.append(("rows file: vertex-row gradient (dy6 - dth6/2) stored under shelfmid:6", rows_entry_ok("shelfmid:6", dV)))
# A1's vertex-shelf stresses transplanted to B' (lam_mid := lam_62 + lam_63): valid only if lam_62 = lam_63.
A1F = sys.argv[6] if len(sys.argv) > 6 else "a1_orig/certs_B.json"
try:
    A1C = json.load(open(A1F))
except FileNotFoundError:
    A1C = None
if A1C is not None:
    ntr = nacc = neq = nincons = 0
    for b in A1C["branches"]:
        rowsA1 = [parse_spec(x) for x in b["rows"]]
        lamA1 = [kparse(x) for x in b["lam"]]
        i2, i3 = rowsA1.index(("shelf", 6, 2)), rowsA1.index(("shelf", 6, 3))
        rowsT = [r for n_, r in enumerate(rowsA1) if n_ not in (i3,)]
        lamT = [lm for n_, lm in enumerate(lamA1) if n_ not in (i3,)]
        j2 = rowsT.index(("shelf", 6, 2)); rowsT[j2] = ("shelfmid", 6); lamT[j2] = kadd(lamA1[i2], lamA1[i3])
        # the stored basis refers to chart-B rows; use it only for the equilibrium/positivity part (basis check skipped)
        tot = {}
        for r, lm in zip(rowsT, lamT):
            g, _ = G(r)
            for kk, v in g.items():
                tot[kk] = kadd(tot[kk], kmul(v, lm)) if kk in tot else kmul(v, lm)
        acc_ = all(kzero(v) for v in tot.values())
        eq62 = kzero(ksub(lamA1[i2], lamA1[i3]))
        ntr += 1; nacc += acc_; neq += eq62
        # mathematically: equilibrium of the transplant holds iff lam_62 = lam_63 (th6 column changes by (lam_62-lam_63)/2)
        if acc_ != eq62:
            nincons += 1
    print("A1 vertex-shelf stresses transplanted to B' (lam_mid = lam_62 + lam_63): equilibrium holds in %d / %d; "
          "lam_62 = lam_63 in %d / %d; inconsistent verdicts %d" % (nacc, ntr, neq, ntr, nincons))
    NC.append(("A1 vertex-shelf stress transplanted to B' where lam_62 != lam_63", nincons > 0 or (nacc > neq)))
for name, accepted in NC:
    check(not accepted, "negative control rejected: " + name)
    print("negative control %-55s -> %s" % (name, "ACCEPTED (BAD)" if accepted else "rejected (good)"))
print("checks run %d, failures %d, negative controls %d (all rejected: %s), time %.1fs" %
      (NCHECK[0], len(FAIL), len(NC), all(not a for _, a in NC), time.time() - T0))
sys.exit(0 if not FAIL else 1)
