"""Independent EXACT replay for the audit of fifteen-core-sanity (xaudit-fifteen-core-sanity).

Written from the definitions in PROBLEM.tex; no code imported from the audited worker.
Arithmetic: fractions.Fraction and an own exact field Q(sqrt2) (a + b*sqrt2, a,b in Q).
No floats in any decision (floats only in printed summaries, labelled).

Admissibility of Q_k = c_k + R_theta_k [-1/2,1/2]^2 in [0,L]^2 (closed squares, boundary contact allowed):
  (A) containment: every vertex in [0,L]^2 (a convex polygon lies in the box iff its vertices do);
  (B) disjoint interiors, two independent tests, both must agree for every pair:
      B1 weak SAT: some edge normal of either square gives projections with max <= min (touching allowed);
      B2 exact area of the intersection polygon (Sutherland-Hodgman clipping in exact arithmetic) is 0
         (for convex bodies: interiors meet <=> intersection has positive area).
Tilt: unsigned tilt tau = dist(theta,(pi/2)Z) = arctan(z), z = |s|/c for the quarter-turn representative
with c > 0, |s| <= c. Certified enclosures of arctan by alternating series (terms decrease for 0<=u<=1),
pi enclosed via Machin's formula (the identity is checked by Gaussian-integer multiplication below).

Replay: /opt/homebrew/bin/python3 xcheck.py        (expected last line: "XCHECK ALL PASS")
"""
import json, os, hashlib
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "fifteen-core-sanity")
V = Fr(11689, 2500)
DELTA = Fr(1, 64)
FAILS = []


def expect(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


# ---------------------------------------------------------------- pi and arctan enclosures
def atan_enc(u, n=40):
    """0 <= u <= 1 rational: (lo, hi) with lo <= arctan(u) <= hi (alternating series, consecutive partial sums)."""
    assert 0 <= u <= 1
    if u == 0:
        return Fr(0), Fr(0)
    s, p, parts = Fr(0), u, []
    for k in range(n):
        s += (-1) ** k * p / (2 * k + 1)
        parts.append(s)
        p *= u * u
    return min(parts[-1], parts[-2]), max(parts[-1], parts[-2])


def pi_enc():
    # Machin: (5+i)^4 (239-i) = 114244 (1+i)  => 4 atan(1/5) - atan(1/239) = pi/4 + 2 pi m; the left side
    # lies in (-1/239, 4/5) subset (-pi/4, 7pi/4) - so m = 0.
    z = (5, 1)
    w = (1, 0)
    for _ in range(4):
        w = (w[0] * z[0] - w[1] * z[1], w[0] * z[1] + w[1] * z[0])
    w = (w[0] * 239 + w[1] * 1, -w[0] * 1 + w[1] * 239)
    assert w[0] == w[1] > 0, w
    a5, a239 = atan_enc(Fr(1, 5), 30), atan_enc(Fr(1, 239), 10)
    return 4 * (4 * a5[0] - a239[1]), 4 * (4 * a5[1] - a239[0])


PI_LO, PI_HI = pi_enc()
assert PI_LO < PI_HI and PI_HI - PI_LO < Fr(1, 10 ** 30)


def canonical(c, s):
    for (a, b) in ((c, s), (-s, c), (-c, -s), (s, -c)):
        if a > 0 and abs(b) <= a:
            return a, b
    raise AssertionError("no canonical representative")


def tilt_enc(c, s):
    """Certified enclosure (lo, hi) in radians of the unsigned tilt of a rational rotation (c, s)."""
    a, b = canonical(c, s)
    z = abs(b) / a
    if z <= Fr(1, 2):
        return atan_enc(z)
    w = (1 - z) / (1 + z)
    lo_w, hi_w = atan_enc(w)
    return PI_LO / 4 - hi_w, PI_HI / 4 - lo_w


def deg_lo(x):
    return x * 180 / PI_HI if x >= 0 else x * 180 / PI_LO


def deg_hi(x):
    return x * 180 / PI_LO if x >= 0 else x * 180 / PI_HI


# ---------------------------------------------------------------- exact field Q(sqrt2)
class Q2:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = Fr(a), Fr(b)

    @staticmethod
    def c(o):
        return o if isinstance(o, Q2) else Q2(o)

    def __add__(x, o):
        o = Q2.c(o); return Q2(x.a + o.a, x.b + o.b)
    __radd__ = __add__

    def __sub__(x, o):
        o = Q2.c(o); return Q2(x.a - o.a, x.b - o.b)

    def __rsub__(x, o):
        return Q2.c(o) - x

    def __neg__(x):
        return Q2(-x.a, -x.b)

    def __mul__(x, o):
        o = Q2.c(o); return Q2(x.a * o.a + 2 * x.b * o.b, x.a * o.b + x.b * o.a)
    __rmul__ = __mul__

    def __truediv__(x, o):
        o = Q2.c(o)
        n = o.a * o.a - 2 * o.b * o.b          # nonzero for o != 0 since sqrt2 is irrational
        assert n != 0
        return x * Q2(o.a / n, -o.b / n)

    def sgn(x):
        a, b = x.a, x.b
        sa, sb = (a > 0) - (a < 0), (b > 0) - (b < 0)
        if sa == 0 or sb == 0 or sa == sb:
            return sa if sa != 0 else sb
        # opposite signs: |a| vs |b| sqrt2
        return sa if a * a > 2 * b * b else sb

    def __lt__(x, o): return (x - o).sgn() < 0
    def __le__(x, o): return (x - o).sgn() <= 0
    def __gt__(x, o): return (x - o).sgn() > 0
    def __ge__(x, o): return (x - o).sgn() >= 0
    def __eq__(x, o): return (x - o).sgn() == 0
    __hash__ = None

    def f(x):
        return float(x.a) + float(x.b) * 2 ** 0.5


def sgn(x):
    return x.sgn() if isinstance(x, Q2) else (x > 0) - (x < 0)


# self-test of the field sign (exact identities)
assert Q2(0, 1) * Q2(0, 1) == 2 and Q2(3, -2).sgn() == 1 and Q2(-3, 2).sgn() == -1 and Q2(1, -1).sgn() == -1
assert Q2(1, 1) / Q2(1, 1) == 1 and Q2(0, Fr(1, 2)) * Q2(0, Fr(1, 2)) == Fr(1, 2)


# ---------------------------------------------------------------- geometry
HALF = Fr(1, 2)


def verts(cx, cy, c, s):
    """Counter-clockwise vertices of cx,cy + R(c,s)[-1/2,1/2]^2."""
    return [(cx + (p * c - q * s) * HALF, cy + (p * s + q * c) * HALF) for (p, q) in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def sat_weak(P, Q, normals):
    for (nx, ny) in normals:
        a = [nx * x + ny * y for (x, y) in P]
        b = [nx * x + ny * y for (x, y) in Q]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def clip_area(P, Q):
    """Exact area of P cap Q for CCW convex polygons (Sutherland-Hodgman, closed half-planes)."""
    out = list(P)
    n = len(Q)
    for i in range(n):
        A, B = Q[i], Q[(i + 1) % n]
        inp, out = out, []
        if not inp:
            break
        m = len(inp)
        for j in range(m):
            S, E = inp[j - 1], inp[j]
            dS, dE = cross(A, B, S), cross(A, B, E)
            inS, inE = sgn(dS) >= 0, sgn(dE) >= 0
            if inE:
                if not inS:
                    t = dS / (dS - dE)
                    out.append((S[0] + t * (E[0] - S[0]), S[1] + t * (E[1] - S[1])))
                out.append(E)
            elif inS:
                t = dS / (dS - dE)
                out.append((S[0] + t * (E[0] - S[0]), S[1] + t * (E[1] - S[1])))
    if len(out) < 3:
        return 0
    ar = 0
    for j in range(len(out)):
        (x1, y1), (x2, y2) = out[j - 1], out[j]
        ar = ar + (x1 * y2 - x2 * y1)
    return ar * HALF


def admissible(sqs, L, verbose_tag=""):
    """sqs: list of (cx, cy, c, s). Returns (ok, reason, stats)."""
    VS = []
    for k, (cx, cy, c, s) in enumerate(sqs):
        if not (c * c + s * s == 1):
            return False, "square %d: c^2+s^2 != 1" % k
        v = verts(cx, cy, c, s)
        for (x, y) in v:
            if not (0 <= x and x <= L and 0 <= y and y <= L):
                return False, "square %d not contained" % k
        VS.append(v)
    for i in range(len(sqs)):
        for j in range(i + 1, len(sqs)):
            ni = [(sqs[i][2], sqs[i][3]), (-sqs[i][3], sqs[i][2])]
            nj = [(sqs[j][2], sqs[j][3]), (-sqs[j][3], sqs[j][2])]
            b1 = sat_weak(VS[i], VS[j], ni + nj)
            ar = clip_area(VS[i], VS[j])
            b2 = sgn(ar) == 0
            assert sgn(ar) >= 0
            if b1 != b2:
                return False, "TEST DISAGREEMENT pair %d,%d (SAT %s, area %s)" % (i, j, b1, ar)
            if not b1:
                return False, "pair %d,%d interiors overlap (area %.3g)" % (i, j, float(ar.f() if isinstance(ar, Q2) else ar))
    return True, "admissible"


# ---------------------------------------------------------------- 1. P_h in Q(sqrt2)
def build_Ph(dy_diamond=0, dL=0, dcol=0):
    h = Q2(0, HALF)
    L = 4 + h - dL
    S = []
    for j in (0, 1):
        for i in range(4):
            S.append((Q2(i) + HALF, Q2(j) + HALF, Q2(1), Q2(0)))
    for x in (Q2(0), 1 + h - dcol, 2 + h, 3 + h):
        for y in (Q2(2), 3 + h):
            S.append((x + HALF, y + HALF, Q2(1), Q2(0)))
    S.append((1 + h * HALF, 3 + h * HALF + dy_diamond, h, h))
    return S, L, h


def check_Ph():
    print("[1] TEAM-A-R02-FCUB: P_h at L = 4 + 1/sqrt2, exact in Q(sqrt2)")
    S, L, h = build_Ph()
    expect(len(S) == 17, "17 squares")
    ok, why = admissible(S, L)
    expect(ok, "P_h admissible in [0,4+1/sqrt2]^2 (containment, weak SAT and zero clip area agree on all 136 pairs): " + why)
    # tilts: 16 exactly axis-parallel (c,s)=(1,0); the diamond has c = s = 1/sqrt2 -> theta = pi/4 exactly
    n0 = sum(1 for q in S if q[2] == 1 and q[3] == 0)
    expect(n0 == 16, "16 squares with (cos,sin) = (1,0), i.e. tilt exactly 0 <= 1/64")
    expect(S[16][2] == S[16][3] and S[16][2] * S[16][2] == HALF, "17th square: cos = sin = 1/sqrt2 (tilt pi/4)")
    # third, analytic test: L1-distance from the diamond centre to every axis square is >= h
    cx, cy = S[16][0], S[16][1]
    okl1, eq = True, 0
    for (x, y, c, s) in S[:16]:
        x0, x1, y0, y1 = x - HALF, x + HALF, y - HALF, y + HALF
        dx = max(x0 - cx, Q2(0), cx - x1)
        dy = max(y0 - cy, Q2(0), cy - y1)
        if dx + dy < h:
            okl1 = False
        if dx + dy == h:
            eq += 1
    expect(okl1 and eq == 4, "L1 test: every axis square at L1-distance >= h from the diamond centre, equality for exactly 4 (the corners (1,3),(1+h,3),(1,3+h),(1+h,3+h))")
    # tightness of the box: max coordinate equals L on both axes
    xs = [p[0] for q in S for p in verts(*q)]
    ys = [p[1] for q in S for p in verts(*q)]
    expect(min(xs) == 0 and min(ys) == 0 and max(xs) == L and max(ys) == L, "vertex bounding box is exactly [0,4+h]^2")
    # L vs V and the decimal rounding 4+1/sqrt2 < 4.7071068 (upper bound rounded up)
    expect(L > V, "4 + 1/sqrt2 > V exactly")
    expect(L < Fr(47071068, 10 ** 7), "4 + 1/sqrt2 < 4.7071068 (safe upward rounding of an upper bound)")
    expect(L > Fr(47071067, 10 ** 7), "4 + 1/sqrt2 > 4.7071067 (so 4.7071068 is the 7-decimal round-up)")
    print("  info L - V = %.9f (float display)" % (L - V).f())
    # negative controls (mutations must be rejected)
    for tag, kw in (("diamond moved up by 1/1000", dict(dy_diamond=Fr(1, 1000))),
                    ("diamond moved down by 1/1000", dict(dy_diamond=-Fr(1, 1000))),
                    ("L reduced by 1/10^12", dict(dL=Fr(1, 10 ** 12))),
                    ("column 1+h moved left by 1/1000", dict(dcol=Fr(1, 1000)))):
        S2, L2, _ = build_Ph(**kw)
        ok2, why2 = admissible(S2, L2)
        expect(not ok2, "mutation rejected (%s): %s" % (tag, why2))
    return S, L


# ---------------------------------------------------------------- 2. rational JSON packings
def load(path):
    d = json.load(open(path))
    sq = [(Fr(q["x"]), Fr(q["y"]), Fr(q["cos"]), Fr(q["sin"])) for q in d["squares"]]
    return sq, Fr(d["L"]), d


def classify(sqs):
    le, gt, und, encs = 0, 0, 0, []
    for (x, y, c, s) in sqs:
        a, b = canonical(c, s)
        lo, hi = tilt_enc(c, s)
        assert lo <= hi
        encs.append((lo, hi))
        if abs(b) <= DELTA * a:          # arctan z <= z <= 1/64
            assert lo <= DELTA
            le += 1
        elif lo > DELTA:
            gt += 1
        else:
            und += 1
    return le, gt, und, encs


GAMMA = V - 4
S0 = Fr(3937, 4000)
DD = V - 4 * S0
D = S0 + DD


def fval(c, s):
    w = abs(c) + abs(s)
    return w - GAMMA * (w * w - 1)


def check_json(name, expect_core, expect_L=None, deg_claim=None):
    path = os.path.join(SRC, "exact_out", name)
    raw = open(path, "rb").read()
    print("[2] %s  sha256 %s" % (name, hashlib.sha256(raw).hexdigest()[:16]))
    sqs, L, d = load(path)
    expect(len(sqs) == 17, "17 squares")
    if expect_L is not None:
        expect(L == expect_L, "L equals the claimed exact value %s" % expect_L)
    ok, why = admissible(sqs, L)
    expect(ok, "admissible in [0,L]^2 with L = %.12f (containment, weak SAT and zero clip area agree): %s" % (float(L), why))
    le, gt, und, encs = classify(sqs)
    expect(und == 0, "every tilt certified either <= 1/64 or > 1/64 (undecided: %d)" % und)
    expect(le == expect_core, "certified tilts <= 1/64: %d (claimed %d); certified > 1/64: %d" % (le, expect_core, gt))
    expect(le >= 15, "in the fifteen-core class (at least fifteen tilts <= 1/64)")
    expect(L > V, "L > V exactly (L - V = %.9f, float display)" % float(L - V))
    h2 = (L - 4) * (L - 4)
    print("  info L %s 4 + 1/sqrt2 (exact: (L-4)^2 %s 1/2)" % (">" if h2 > HALF else "<=", ">" if h2 > HALF else "<="))
    exc = [(k, encs[k]) for k in range(17) if encs[k][0] > DELTA]
    for k, (lo, hi) in exc:
        print("  info square %d: certified tilt in [%.6f, %.6f] deg" % (k, float(deg_lo(lo)), float(deg_hi(hi))))
    if deg_claim is not None:
        expect(all(deg_lo(lo) >= deg_claim for _, (lo, hi) in exc), "every exceptional tilt certified >= %s deg" % deg_claim)
    if len(exc) == 2:
        F = sum(fval(sqs[k][2], sqs[k][3]) for k, _ in exc)
        expect(F <= D, "F = f_1 + f_2 = %.6f <= D = 34457/20000 = 1.72285 (exact rational comparison; gamma = V-4, D = s+d at s = 3937/4000)" % float(F))
    # negative controls
    cxm = L / 2
    shrunk = [(cxm + (x - cxm) * Fr(99, 100), cxm + (y - cxm) * Fr(99, 100), c, s) for (x, y, c, s) in sqs]
    okm, whym = admissible(shrunk, L)
    expect(not okm, "mutation rejected (centres contracted by 1%% about the box centre): %s" % whym)
    moved = [(x - Fr(1, 10 ** 9), y - Fr(1, 10 ** 9), c, s) for (x, y, c, s) in sqs]
    okm, whym = admissible(moved, L)
    expect(not okm, "mutation rejected (translation by -1e-9 in both axes): %s" % whym)
    return sqs, L


# ---------------------------------------------------------------- 3. E1 control
def check_e1():
    path = os.path.join(HERE, "e1_rational_at_V.json")
    raw = open(path, "rb").read()
    hsh = hashlib.sha256(raw).hexdigest()
    print("[3] E1 control: Team B 49d4f23 lp-branch/e1_rational_at_V.json (own git-show copy) sha256 %s" % hsh[:16])
    expect(hsh == "80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70", "hash equals the producer's copy")
    sqs, L, d = load(path)
    expect(L == V, "L = V exactly")
    ok, why = admissible(sqs, L)
    expect(ok, "E1 rationalised at L = V is admissible: " + why)
    le, gt, und, encs = classify(sqs)
    expect(le == 10 and gt == 7 and und == 0, "E1: 10 tilts certified <= 1/64, 7 certified > 1/64 -> E1 is NOT in the fifteen-core class")
    return sqs, L


# ---------------------------------------------------------------- 4. side remarks (scope and a rounding slip)
def check_remarks():
    print("[4] side remarks")
    d = DELTA
    ell_lo = 1 - d - d * d / 2 - d ** 3 / 6      # cos d >= 1-d^2/2, sin d >= d-d^3/6, sin 2d <= 2d
    s = Fr(3937, 4000)
    expect(ell_lo >= s, "ell(1/64) = cos d + sin d - sin 2d >= 1 - d - d^2/2 - d^3/6 >= s = 3937/4000")
    expect((5 * s - 4) * (5 * s - 4) > HALF and 5 * s > 4, "5s = 4.92125 > 4 + 1/sqrt2, and 4s = 3.937 < V: TOKEN_STRUCTURE cor:packing "
           "(TKPG, audited) applies to every class packing with 4 < L < 4.92125 (grid of 4+4+4+3 cores)")
    # the producer's remark 'for tilt >= 38 deg, w >= 1.4037 and f <= 0.748': w(38deg) = sqrt2 cos(7deg)
    xlo, xhi = 7 * PI_LO / 180, 7 * PI_HI / 180
    cos_hi = 1 - xlo * xlo / 2 + xlo ** 4 / 24
    cos_lo = 1 - xhi * xhi / 2
    expect(2 * cos_hi * cos_hi < Fr(14037, 10000) ** 2, "slip confirmed: w(38 deg) = sqrt2 cos 7deg < 1.4037 (the remark's rounding is in the unsafe direction)")
    f = lambda w: w - GAMMA * (w * w - 1)
    expect(2 * cos_lo * cos_lo >= Fr(14036, 10000) ** 2, "repair: w(38 deg) >= 1.4036")
    expect(f(Fr(14036, 10000)) <= Fr(7483, 10000) and 2 * Fr(7483, 10000) < D and 2 * GAMMA * 1 > 1,
           "repair: f decreasing on [1,sqrt2] (2*gamma > 1), f(1.4036) <= 0.7483, 2*0.7483 = 1.4966 < D")


if __name__ == "__main__":
    print("pi enclosure width %.3g" % float(PI_HI - PI_LO))
    check_Ph()
    check_json("best_relax.json", 16)
    check_json("best_forced.json", 15, expect_L=Fr(449394205122733, 95471118200000), deg_claim=Fr(4487, 100))
    check_e1()
    check_remarks()
    print("XCHECK ALL PASS" if not FAILS else "XCHECK FAILURES: %d" % len(FAILS))
