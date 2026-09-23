#!/usr/bin/env python3
"""Resolver check for objection f0 of worker e1-exact-at-U (Team A run 20260923-01):
"Producer certificate wording and provenance (exact_certificate.txt, sympy dependency)".

Own code, Python standard library only (fractions.Fraction and exact integers).  No float
enters any decision; floats appear only in labelled human-readable printouts.  Nothing from
the archive or from the e1-exact-at-U worker is imported or executed; archived files are
read as DATA (the TeX formulas were transcribed by hand from SOLUTION.tex, the certificate
text files are parsed, candidate_data.json decimals are used as a transcription cross-check).

What is decided (all exactly):
  (A) Sturm: P_t has exactly one root t0 in (3/8, 1/2]; both archived "isolating interval"
      lines ([479/1024,15/32] and [239/512,15/32]) contain t0 and isolate it (Sturm count 1).
  (B) The packing of SOLUTION.tex Table tab:squares over K = Q[t]/(P_t); cos^2+sin^2 = 1.
  (C) Containment counts (29 exact zeros, 243 strictly positive) as in the certificate header.
  (D) For EVERY one of the 136 certificate lines "pair(i,j) separated by edge-line (a) of
      sq o; vertex signs [...]": recompute the four signs of n.(v - a_o) - 1/2 exactly and
      compare with the printed list.  Count pairs with a zero sign (the archived "contact").
  (E) Genuine contact (closed squares meet) for each pair, decided exactly from the chosen
      weakly separating line: Q_i cap Q_j = edge(Q_o) cap conv{vertices of Q_other on line}.
  (E0) Synthetic controls of the contact classifier (P, E, V, strict, and two zero-sign
       NON-contacts, one at distance 1e-30).
  (E') Cross-check: contact <=> no edge normal of either square strictly separates (all 136).
  (F) Direct rational proof for (1,9) and (12,14): vertical gap exactly L - 2 > 0.
  (G) L bracket 4.6755 < L(t0) < 4.6756 = V = 11689/2500; P_L(L) = 0 in K; Sturm count of
      P_L on (4.6755, 4.6756] is 1 (so L(t0) is the unique root of P_L there).

Replay (from the worktree root; expected last line "F0 CHECK: ALL ASSERTIONS PASS"):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/e1-exact-at-U-f0/f0_check.py
Never run with python -O (assertions are the certificate).
Mutation controls (must FAIL): F0_MUTATE=sq9_right_1e-30 or F0_MUTATE=sq14_down_1e-30.
"""
import json
import os
import re
import sys
import hashlib
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
for _ in range(6):
    ROOT = os.path.dirname(ROOT)
ARCH = os.path.join(ROOT, "archive", "legacy_workspace")
CERT_A = os.path.join(ARCH, "certificates", "exact_certificate.txt")   # cited by claims.json
CERT_B = os.path.join(ARCH, "exact_certificate.txt")                   # second copy
CAND = os.path.join(ARCH, "candidate_data.json")

assert sys.flags.optimize == 0, "never run with -O"


# ------------------------------------------------------------------ polynomials over Q
def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def padd(a, b):
    n = max(len(a), len(b))
    return trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)])


def pneg(a):
    return [-x for x in a]


def pmul(a, b):
    if not a or not b:
        return []
    r = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x == 0:
            continue
        for j, y in enumerate(b):
            r[i + j] += x * y
    return trim(r)


def pdivmod(a, b):
    a = [F(x) for x in trim(a)]
    b = trim(b)
    assert b, "division by zero polynomial"
    q = [F(0)] * max(len(a) - len(b) + 1, 1)
    lb = F(b[-1])
    while len(a) >= len(b) and a:
        k = len(a) - len(b)
        f = a[-1] / lb
        q[k] = f
        for i, y in enumerate(b):
            a[i + k] -= f * y
        a = trim(a)
    return trim(q), a


def pderiv(a):
    return trim([i * a[i] for i in range(1, len(a))])


def peval(a, x):
    r = F(0)
    for c in reversed(a):
        r = r * x + c
    return r


# P_t transcribed from SOLUTION.tex eq:Pt (descending powers t^18 .. t^0)
PT_DESC = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
PT = [F(c) for c in reversed(PT_DESC)]
assert len(PT) == 19 and PT[-1] == 1
# P_L transcribed from SOLUTION.tex eq:PL (descending X^18 .. X^0)
PL_DESC = [4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062,
           -18310153596, 32970034584, -18522084588, -93528282146, 350268230564,
           -662986732745, 808819596154, -660388959899, 358189195800, -126167814419,
           26662976550, -2631254953]
PLP = [F(c) for c in reversed(PL_DESC)]


# ------------------------------------------------------------------ Sturm (exact)
def sturm_chain(p):
    ch = [trim(p), pderiv(p)]
    while ch[-1] and len(ch[-1]) > 1:
        _, r = pdivmod(ch[-2], ch[-1])
        if not r:
            break
        ch.append(pneg(r))
    return ch


def variations(ch, x):
    s = [peval(q, x) for q in ch]
    s = [v for v in s if v != 0]
    return sum(1 for u, v in zip(s, s[1:]) if (u < 0) != (v < 0))


STURM_PT = sturm_chain(PT)


def sturm_count(ch, a, b):
    """number of distinct real roots in (a,b], valid when p(a) != 0 (Sturm's theorem)."""
    assert peval(ch[0], a) != 0
    return variations(ch, a) - variations(ch, b)


# ------------------------------------------------------------------ number field K
class K:
    """element of Q[t]/(P_t), stored reduced (degree < 18), ascending Fraction coefficients."""
    __slots__ = ("c",)

    def __init__(self, c):
        c = trim([F(x) for x in c])
        if len(c) >= 19:
            _, c = pdivmod(c, PT)
        self.c = c

    @staticmethod
    def lift(o):
        return o if isinstance(o, K) else K([F(o)] if o != 0 else [])

    def __add__(self, o):
        return K(padd(self.c, K.lift(o).c))

    __radd__ = __add__

    def __neg__(self):
        return K(pneg(self.c))

    def __sub__(self, o):
        return self + (-K.lift(o))

    def __rsub__(self, o):
        return K.lift(o) + (-self)

    def __mul__(self, o):
        return K(pmul(self.c, K.lift(o).c))

    __rmul__ = __mul__

    def __pow__(self, n):
        r = K([1])
        for _ in range(n):
            r = r * self
        return r

    def inv(self):
        # extended Euclid in Q[t]: s*self + u*P_t = g (g a nonzero constant) => self^-1 = s/g
        r0, r1 = PT[:], self.c[:]
        s0, s1 = [], [F(1)]
        while r1:
            q, r = pdivmod(r0, r1)
            r0, r1 = r1, r
            s0, s1 = s1, padd(s0, pneg(pmul(q, s1)))
        assert len(r0) == 1, "not invertible in K (common factor with P_t)"
        res = K([x / r0[0] for x in s0])
        assert (res * self).c == [F(1)], "inverse check failed"
        return res

    def __truediv__(self, o):
        return self * K.lift(o).inv()

    def iszero(self):
        return not self.c


# ------------------------------------------------------------------ root isolation and signs
A0, B0 = F(3, 8), F(1, 2)
assert peval(PT, A0) < 0 < peval(PT, B0)
N_ROOTS_ISO = sturm_count(STURM_PT, A0, B0)
N_ROOTS_REAL = variations(STURM_PT, F(-10 ** 6)) - variations(STURM_PT, F(10 ** 6))
# all real roots of P_t lie in [-1-max|a_i|, 1+max|a_i|] = [-381, 381] (Cauchy bound)
assert N_ROOTS_ISO == 1, N_ROOTS_ISO


class Iso:
    """t0 in (a,b) with P_t(a) < 0 < P_t(b); dyadic bisection, exact signs."""

    def __init__(self):
        self.a, self.b = A0, B0
        self.levels = {}

    def at_width_exp(self, k):
        """isolating interval of width <= 2^-k (dyadic endpoints)."""
        while (self.b - self.a) > F(1, 2 ** k):
            m = (self.a + self.b) / 2
            v = peval(PT, m)
            assert v != 0, "rational root hit (impossible for t0 by Sturm/IVT bookkeeping)"
            if v < 0:
                self.a = m
            else:
                self.b = m
        return self.a, self.b


ISO = Iso()


def enclose(p, a, b):
    """exact enclosure [lo, hi] of p(x) for all x in [a,b], 0 < a < b (interval Horner).
    Proof: y_n = p_n; y_i = y_{i+1} x + p_i.  If y_{i+1} in [lo,hi] and x in [a,b] then
    y_{i+1} x lies between the min and max of the four corner products (bilinear map on a
    box attains its extrema at corners), so the invariant propagates; all in exact Q."""
    assert 0 < a < b
    lo = hi = F(0)
    for c in reversed(p):
        q = (lo * a, lo * b, hi * a, hi * b)
        lo, hi = min(q) + c, max(q) + c
    return lo, hi


def sign(x):
    """exact sign of x(t0): 0 only for the zero element of K (then x(t0) = 0 by the
    evaluation homomorphism); otherwise decided by an enclosure excluding 0."""
    if x.iszero():
        return 0
    for k in (80, 160, 320, 640, 1280):
        a, b = ISO.at_width_exp(k)
        lo, hi = enclose(x.c, a, b)
        if lo > 0:
            return 1
        if hi < 0:
            return -1
    raise AssertionError("sign undecided (element nonzero in K but not separated from 0)")


def enclosure_value(x, k=400):
    a, b = ISO.at_width_exp(k)
    return enclose(x.c, a, b) if not x.iszero() else (F(0), F(0))


# ------------------------------------------------------------------ the packing (SOLUTION.tex)
t = K([0, 1])
T = t * t + 1
D = t * t - 2 * t - 1
L = (t + 1) * (t + 5) / (1 + 2 * t - t * t)
c = (1 - t * t) / (1 + t * t)
s = (2 * t) / (1 + t * t)
W_NUM_DESC = [-600151, -4615129, -14153279, -21798257, -47351642, -123731249, -115522594,
              14421191, -89151527, 138987791, 209111141, 188406773, -23764236, -94078031,
              -52665380, -8098075, 14926500, 3689786]          # t^17 .. t^0
w = K([F(x, 4958176) for x in reversed(W_NUM_DESC)])
c7 = (1 - w * w) / (1 + w * w)
s7 = (2 * w) / (1 + w * w)


def poly_t(desc):
    return K([F(x) for x in reversed(desc)])


T2D = T * T * D
x3 = poly_t([1, -12, -9, 0, -13, -4, -3]) / (2 * T2D)
y3 = -poly_t([1, 12, -9, 16, 11, 4, 5]) / (2 * T2D)
x8 = -poly_t([1, 4, 7, 24, 11, 4, 5]) / (2 * T2D)
y8 = poly_t([1, -8, -13, -16, -5, -8, -7]) / (2 * T2D)
x0 = -poly_t([3, 0, -8, 56, 30, 32, 16, 8, 7]) / (2 * T * T * T * D)
y0 = poly_t([1, 4, -36, -36, -18, -20, -20, -12, -7]) / (2 * T * T * T * D)
x5 = -poly_t([1, 16, 10, 8, 9]) / (2 * T * D)
y5 = poly_t([3, 2, 5]) / (2 * T)
x13 = poly_t([151, -1052, -2151, 0, -2651, -948, -349]) / (250 * T2D)
y13 = poly_t([125, -2052, 979, -2000, -1521, 52, -375]) / (250 * T2D)
x4 = -poly_t([21, 8, 379, 600, 479, 192, 121]) / (50 * T2D)
y4 = poly_t([75, -308, -359, -400, -159, -92, -125]) / (50 * T2D)
y15 = -poly_t([1, 14, 6, -6, -7]) / (2 * (t - 1) * (t + 1) * D)
x10 = poly_t([2, 7, 2, 3]) / (2 * T)

w2, w3, w4 = w ** 2, w ** 3, w ** 4
t2, t3, t4 = t ** 2, t ** 3, t ** 4
x7 = (t2 * w4 - 6 * t2 * w3 + 4 * t2 * w2 + 10 * t2 * w + 3 * t2
      - w4 - 2 * w3 - 4 * w2 - 2 * w - 3) / (2 * (t - 1) * (t + 1) * (w2 + 1) ** 2)
y7 = -(3 * t4 * w4 - 2 * t4 * w3 - 8 * t4 * w2 - 2 * t4 * w + 5 * t4
       + 10 * t3 * w4 + 4 * t3 * w3 + 48 * t3 * w2 + 4 * t3 * w + 6 * t3
       + 6 * t2 * w4 + 4 * t2 * w3 + 24 * t2 * w2 + 4 * t2 * w + 2 * t2
       - 10 * t * w4 - 4 * t * w3 - 16 * t * w2 - 4 * t * w - 6 * t
       - 9 * w4 - 2 * w3 - 16 * w2 - 2 * w - 7) / (2 * (t - 1) * (t + 1) * (w2 + 1) ** 2 * D)

H = K([F(1, 2)])
ONE, ZERO = K([1]), K([])
SQ = [  # (x, y, cos, sin), SOLUTION.tex Table tab:squares
    (x0, y0, c, s), (H, L - H, ONE, ZERO), (H, H, ONE, ZERO), (x3, y3, c, s),
    (x4, y4, c, s), (x5, y5, c, s), (H, 3 * H, ONE, ZERO), (x7, y7, c7, s7),
    (x8, y8, c, s), (3 * H, H, ONE, ZERO), (x10, L - H, ONE, ZERO), (L - H, H, ONE, ZERO),
    (L - 3 * H, H, ONE, ZERO), (x13, y13, c, s), (L - H, L - H, ONE, ZERO),
    (H, y15, ONE, ZERO), (L - H, 3 * H, ONE, ZERO)]

for j, (X, Y, C, S) in enumerate(SQ):
    assert (C * C + S * S - 1).iszero(), f"sq{j}: cos^2+sin^2 != 1"

# vertex order used by the archived certificate: (e1,e2) = (1,1),(-1,1),(-1,-1),(1,-1),
# vertex = a + (e1*u + e2*v)/2 with u = (C,S), v = (-S,C)
SIGNS = ((1, 1), (-1, 1), (-1, -1), (1, -1))


def verts(q):
    X, Y, C, S = q
    return [(X + (e1 * C - e2 * S) * H, Y + (e1 * S + e2 * C) * H) for e1, e2 in SIGNS]


V = [verts(q) for q in SQ]


def normal_and_tangent(q, name):
    _, _, C, S = q
    return {"u+": ((C, S), (-S, C)), "v+": ((-S, C), (C, S)),
            "u-": ((-C, -S), (-S, C)), "v-": ((S, -C), (C, S))}[name]


# ------------------------------------------------------------------ (A) intervals
def check_interval(a, b):
    fa, fb = peval(PT, a), peval(PT, b)
    return {"P(a)<0<P(b)": fa < 0 < fb, "subset of [3/8,1/2]": A0 <= a < b <= B0,
            "sturm count (a,b]": sturm_count(STURM_PT, a, b), "width": str(b - a)}


print("P_t: Sturm roots in (3/8,1/2]:", N_ROOTS_ISO, "; real roots total:", N_ROOTS_REAL)
IA = check_interval(F(239, 512), F(15, 32))
IB = check_interval(F(479, 1024), F(15, 32))
print("certificates/exact_certificate.txt interval [239/512,15/32]:", IA)
print("exact_certificate.txt interval [479/1024,15/32]:", IB)
for I in (IA, IB):
    assert I["P(a)<0<P(b)"] and I["subset of [3/8,1/2]"] and I["sturm count (a,b]"] == 1
assert F(479, 1024) > F(239, 512)       # nested: the 7-bisection interval is inside the 6-one
# bisection bookkeeping: width (1/8)/2^6 and (1/8)/2^7, dyadic grid of [3/8,1/2]
assert F(15, 32) - F(239, 512) == F(1, 8) / 2 ** 6 and F(15, 32) - F(479, 1024) == F(1, 8) / 2 ** 7
assert ((F(239, 512) - A0) * 8 * 2 ** 6).denominator == 1
assert ((F(479, 1024) - A0) * 8 * 2 ** 7).denominator == 1

# ------------------------------------------------------------------ transcription cross-check
cand = json.load(open(CAND))
ERR = F(1, 10 ** 55)


def close_to(x, dec):
    lo, hi = enclosure_value(x)
    d = F(dec)
    return lo - ERR <= d <= hi + ERR


tl, th = ISO.at_width_exp(400)
assert tl - ERR <= F(cand["t0"]) <= th + ERR
assert close_to(L, cand["L"])
for q in cand["squares"]:
    i = q["i"]
    X, Y, C, S = SQ[i]
    assert close_to(X, q["x"]) and close_to(Y, q["y"]), f"centre {i}"
    assert close_to(C, q["cos"]) and close_to(S, q["sin"]), f"angle {i}"
print("transcription: all 17 centres, cos, sin, L, t0 agree with candidate_data.json to 1e-55")

# ------------------------------------------------------------------ (G) L bracket, P_L(L)=0
assert sign(L - F(46755, 10000)) == 1 and sign(F(46756, 10000) - L) == 1
V_BOUND = F(11689, 2500)
assert V_BOUND == F(46756, 10000)
acc = ZERO
for coef in PL_DESC:
    acc = acc * L + coef
assert acc.iszero(), "P_L(L) != 0 in K"
# P_L has exactly one real root in (4.6755, 4.6756] (Sturm), so U := L(t0) is THE root there
STURM_PL = sturm_chain(PLP)
N_PL_ISO = sturm_count(STURM_PL, F(46755, 10000), F(46756, 10000))
assert N_PL_ISO == 1 and peval(PLP, F(46755, 10000)) * peval(PLP, F(46756, 10000)) < 0
# L > 2 on the whole interval [3/8,1/2] (used in (F)): numerator increasing, denominator <= 7/4
assert F(11, 8) * F(43, 8) / F(7, 4) == F(473, 112) and F(473, 112) > 2
print("L bracket 4.6755 < L(t0) < 4.6756 = V exact; P_L(L) = 0 in K; Sturm: P_L has",
      N_PL_ISO, "root in (4.6755,4.6756]; L >= 473/112 > 2 on [3/8,1/2]")

# mutation controls (negative controls for this checker; default: none).  Applied AFTER the
# transcription cross-check so that the certificate comparison itself is exercised.
MUT = os.environ.get("F0_MUTATE", "")
if MUT == "sq9_right_1e-30":          # rattler 9 moved right: contact 2-9 must open
    X9, Y9, C9, S9 = SQ[9]
    SQ[9] = (X9 + F(1, 10 ** 30), Y9, C9, S9)
elif MUT == "sq14_down_1e-30":        # square 14 lowered: pair (12,14) signs unchanged on x=L-1
    X14, Y14, C14, S14 = SQ[14]
    SQ[14] = (X14, Y14 - F(1, 10 ** 30), C14, S14)
elif MUT:
    raise SystemExit("unknown mutation")
V = [verts(q) for q in SQ]

# ------------------------------------------------------------------ (C) containment
nz = ns = 0
for j in range(17):
    for (px, py) in V[j]:
        for g in (px, py, L - px, L - py):
            sg = sign(g)
            assert sg >= 0
            nz += (sg == 0)
            ns += (sg > 0)
print(f"containment: {ns} strict, {nz} exact zeros")
assert (ns, nz) == (243, 29)

# ------------------------------------------------------------------ (D),(E) certificate lines
LINE_RE = re.compile(r"pair\(\s*(\d+),\s*(\d+)\) separated by edge-line \((u\+|v\+|u-|v-)\) "
                     r"of sq\s*(\d+); vertex signs \[([-0-9, ]+)\]")


def parse(path):
    txt = open(path).read()
    head = txt.splitlines()[:4]
    rows = [(int(a), int(b), ax, int(o), [int(v) for v in sg.split(",")])
            for a, b, ax, o, sg in LINE_RE.findall(txt)]
    return head, rows, hashlib.sha256(txt.encode()).hexdigest()


headA, rowsA, shaA = parse(CERT_A)
headB, rowsB, shaB = parse(CERT_B)
print("cert A (certificates/) sha256", shaA[:16], "| header:", headA[1:4])
print("cert B (legacy_workspace/) sha256", shaB[:16], "| header:", headB[1:4])
assert rowsA == rowsB and len(rowsA) == 136
assert sorted((i, j) for i, j, *_ in rowsA) == [(i, j) for i in range(17) for j in range(i + 1, 17)]
assert headA[2] == headB[2] == "containment: 243 strict, 29 exact zeros"
assert headA[3] == headB[3] == "separation: 136 pairs, 24 with a contact"

def classify(qo, qother, ax):
    """signs of the 4 margins of Q_other w.r.t. edge line ax of Q_o, and the exact contact
    type.  Requires all signs >= 0 (weak separation).  Then
       Q_o cap Q_other = edge_ax(Q_o) cap conv{vertices of Q_other with margin 0},
    both segments lying on the line; they meet iff [lo_t,hi_t] meets [-1/2,1/2] in the
    tangential coordinate tau = m.(z - a_o)."""
    X, Y, C, S = qo
    (nx, ny), (mx, my) = normal_and_tangent(qo, ax)
    vo = verts(qother)
    sg = [sign(nx * (px - X) + ny * (py - Y) - H) for (px, py) in vo]
    if min(sg) < 0:
        return sg, "NOT-WEAKLY-SEPARATING"
    if min(sg) > 0:
        return sg, "strict"
    taus = [mx * (vo[k][0] - X) + my * (vo[k][1] - Y) for k in range(4) if sg[k] == 0]
    assert 1 <= len(taus) <= 2
    if len(taus) == 1:
        lo_t = hi_t = taus[0]
    elif sign(taus[1] - taus[0]) >= 0:
        lo_t, hi_t = taus[0], taus[1]
    else:
        lo_t, hi_t = taus[1], taus[0]
    if not (sign(H - lo_t) >= 0 and sign(hi_t + H) >= 0):
        return sg, "NO-CONTACT(vertex on line outside edge)"
    right = hi_t if sign(H - hi_t) >= 0 else H          # min(hi_t, 1/2)
    left = lo_t if sign(lo_t + H) >= 0 else -H           # max(lo_t, -1/2)
    if len(taus) == 1:
        return sg, ("V(corner)" if sign(H - lo_t) * sign(lo_t + H) == 0 else "V")
    return sg, ("E" if sign(right - left) > 0 else "P")


# synthetic unit tests of classify (rational configurations, answers known by hand)
_A = (H, H, ONE, ZERO)                                   # [0,1]^2
_T = [((3 * H, 3 * H), "P"),                             # [1,2]x[1,2]: corner at (1,1)
      ((3 * H, 3 * H + F(1, 10 ** 30)), "NO-CONTACT(vertex on line outside edge)"),
      ((3 * H, K([1])), "E"),                            # [1,2]x[1/2,3/2]
      ((3 * H, 5 * H), "NO-CONTACT(vertex on line outside edge)"),  # like (1,9)
      ((3 * H + F(1, 10 ** 30), H), "strict")]
for (cx, cy), want in _T:
    got_sg, got_kind = classify(_A, (cx, cy, ONE, ZERO), "u+")
    assert got_kind == want, (got_kind, want)
# tilted by 3-4-5 rotation, one vertex exactly at (1, 1/2): V contact on the u+ edge of _A
_c, _s = F(4, 5), F(3, 5)
_Bq = (K([F(1) - ((-1) * _c - 1 * _s) / 2]), K([F(1, 2) - ((-1) * _s + 1 * _c) / 2]),
       K([_c]), K([_s]))                                 # vertex (e1,e2)=(-1,+1) placed at (1,1/2)
assert classify(_A, _Bq, "u+")[1] == "V"
print("classify: synthetic controls P / no-contact(1e-30) / E / no-contact / strict / V pass")

contacts, zero_sign_pairs, results = [], [], []
for (i, j, ax, o, printed) in rowsA:
    assert o in (i, j)
    other = j if o == i else i
    sg, kind = classify(SQ[o], SQ[other], ax)
    assert sg == printed, f"pair ({i},{j}): recomputed {sg} != printed {printed}"
    assert min(sg) >= 0                      # weakly separating: interiors disjoint
    if kind == "strict":
        results.append((i, j, "strict"))      # closed squares disjoint
        continue
    zero_sign_pairs.append((i, j))
    results.append((i, j, kind))
    if not kind.startswith("NO-CONTACT"):
        contacts.append((i, j, kind))

noncontact_zero = [(i, j) for (i, j, r) in results if r.startswith("NO-CONTACT")]
print("pairs with a zero vertex sign on the certificate's line:", len(zero_sign_pairs))
print("genuine contacts (closed squares meet):", len(contacts), contacts)
print("zero-sign pairs that are NOT contacts:", noncontact_zero)
assert len(zero_sign_pairs) == 24 and len(contacts) == 22
assert noncontact_zero == [(1, 9), (12, 14)]
EXPECT = {"E": {(0, 5), (0, 8), (2, 6), (2, 9), (3, 8), (3, 13), (4, 8), (11, 12), (11, 16)},
          "V": {(0, 10), (0, 14), (1, 7), (3, 6), (3, 15), (4, 16), (5, 16), (7, 8), (7, 10),
                (7, 15), (12, 13)},
          "P": {(6, 9), (12, 16)}}
got = {k: {(i, j) for (i, j, kk) in contacts if kk == k} for k in ("E", "V", "P", "V(corner)")}
print("types: E", len(got["E"]), "V", len(got["V"]), "P", len(got["P"]),
      "V(corner)", len(got["V(corner)"]))
assert got["E"] == EXPECT["E"] and got["V"] == EXPECT["V"] and got["P"] == EXPECT["P"]
assert not got["V(corner)"]

# ------------------------------------------------------------------ (F) direct proof (1,9), (12,14)
# Q1 = [0,1]x[L-1,L], Q9 = [1,2]x[0,1], Q12 = [L-2,L-1]x[0,1], Q14 = [L-1,L]x[L-1,L]
for (a, b) in ((1, 9), (12, 14)):
    (Xa, Ya, Ca, Sa), (Xb, Yb, Cb, Sb) = SQ[a], SQ[b]
    assert Ca.c == [1] and Sa.iszero() and Cb.c == [1] and Sb.iszero()
    gap = (Ya - H) - (Yb + H) if sign(Ya - Yb) > 0 else (Yb - H) - (Ya + H)
    assert (gap - (L - 2)).iszero(), "vertical gap is not exactly L-2"
    assert sign(gap) == 1
print("(1,9), (12,14): axis-parallel, vertical gap exactly L-2 > 0 (strict separation by a"
      " horizontal line); each has two vertices on the certificate's vertical line")

# ------------------------------------------------------------------ (E') intrinsic cross-check
# Closed convex polygons Q_i, Q_j are disjoint iff some edge normal m of Q_i or Q_j (8 choices
# counting sign) strictly separates them (0 not in the Minkowski difference Q_j - Q_i, whose
# edges are parallel to edges of Q_i or Q_j).  Along m = edge normal of Q_o the gap is
# min over vertices v of Q_other of m.(v - a_o) - 1/2, i.e. the minimum of the 4 margins.
# This characterisation is independent of which weakly separating line a certificate chose.
intrinsic_contacts = []
for i in range(17):
    for j in range(i + 1, 17):
        strict = False
        for o, other in ((i, j), (j, i)):
            X, Y, C, S = SQ[o]
            for ax in ("u+", "v+", "u-", "v-"):
                (nx, ny), _ = normal_and_tangent(SQ[o], ax)
                if all(sign(nx * (px - X) + ny * (py - Y) - H) > 0 for (px, py) in V[other]):
                    strict = True
                    break
            if strict:
                break
        if not strict:
            intrinsic_contacts.append((i, j))
print("intrinsic cross-check: pairs with no strictly separating edge normal:",
      len(intrinsic_contacts))
assert intrinsic_contacts == [(i, j) for (i, j, _) in contacts]

# ------------------------------------------------------------------ summary
out = {
    "sturm_roots_P_t_in_(3/8,1/2]": N_ROOTS_ISO, "real_roots_P_t": N_ROOTS_REAL,
    "interval_certificates_dir": IA, "interval_legacy_dir": IB,
    "cert_sha256": {"certificates/exact_certificate.txt": shaA,
                    "exact_certificate.txt": shaB},
    "sturm_roots_P_L_in_(4.6755,4.6756]": N_PL_ISO,
    "containment": {"strict": ns, "zero": nz},
    "pair_lines_recomputed_equal_printed": 136,
    "zero_sign_pairs": len(zero_sign_pairs), "genuine_contacts": len(contacts),
    "zero_sign_noncontacts": noncontact_zero,
    "contact_types": {k: sorted(map(list, v)) for k, v in got.items() if v},
    "intrinsic_contacts_all_8_normals": len(intrinsic_contacts),
}
with open(os.path.join(HERE, "f0_check_summary.json"), "w") as fh:
    json.dump(out, fh, indent=1, default=str)
print("F0 CHECK: ALL ASSERTIONS PASS")
