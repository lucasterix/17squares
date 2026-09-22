"""Exact checks for the resolution of the objection on cor:support(iv)
(TEAM-B-R01-LPSUPPORT, DERIVATION.tex at 532630f).  Own code; imports no
Team A auditor or Team B code.

Part A (Fraction, Sturm): the E1 polynomial P_L (coefficients as recorded in
  archive/legacy_workspace/root_exact3.py, which defines U in claim E1) has
  exactly one root in (46755/10000, 46756/10000] and exactly one root in
  (LO, HI], LO = 467553009/10^8, HI = 467553010/10^8; hence U <= HI.  Then
  HI*(1 + PSI0) <= V with PSI0 = 1/70000, which gives the rotation window of
  the repaired statement (c).
Part B (Fraction): Team B's rational packing E1_V (e1_rational_at_V.json,
  blob 961547f at 532630f) is admissible at L = V (vertex containment and, for
  each of the 136 pairs, a separating edge normal with the exact threshold);
  the same for its 8 images under the symmetries of [0,V]^2 (and a check that
  their angle vectors are eps*theta mod pi/2, eps = +-1), and for two
  NON-dihedral rigid images: rotation by psi = 2*atan(10^-6) about (V/2,V/2),
  and that rotation composed with x -> V-x.
Part C (floats, DISCOVERY / information only): the range of rotation angles
  psi for which the rotated archive E1 (60-digit decimals) still fits in
  [0,V]^2 after re-centring.

Replay (from the worktree root):
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 \
    teams/team-a/runs/20260923-01/resolve/xaudit-b-lp-f0/rf_check.py
Expected last line: RF CHECK PASS
"""
import hashlib
import json
import math
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
V = F(11689, 2500)
ok = True


_sink = None


def need(cond, msg):
    global ok
    if not cond:
        if _sink is not None:
            _sink.append(msg)
            return
        ok = False
        print("FAIL:", msg)


def blob_sha1(path):
    data = open(path, "rb").read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


# ---------------------------------------------------------------- Part A
PL_C = [4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062,
        -18310153596, 32970034584, -18522084588, -93528282146, 350268230564,
        -662986732745, 808819596154, -660388959899, 358189195800, -126167814419,
        26662976550, -2631254953]  # descending, degree 18 (claim E1's P_L)


def pev(p, x):  # p ascending
    acc = F(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def trim(p):
    while p and p[-1] == 0:
        p.pop()
    return p


def prem(a, b):  # remainder of a by b, ascending Fraction lists
    a = a[:]
    while len(a) >= len(b) and trim(a):
        if len(a) < len(b):
            break
        q = a[-1] / b[-1]
        sh = len(a) - len(b)
        for k in range(len(b)):
            a[sh + k] -= q * b[k]
        a.pop()  # leading term cancelled exactly
        trim(a)
    return a


def sturm_chain(p):
    d = [F(k) * p[k] for k in range(1, len(p))]
    ch = [p, d]
    while True:
        r = prem(ch[-2], ch[-1])
        if not r:
            break
        ch.append([-c for c in r])
    return ch


def variations(ch, x):
    signs = [s for s in ((pev(q, x) > 0) - (pev(q, x) < 0) for q in ch) if s != 0]
    return sum(1 for u, v in zip(signs, signs[1:]) if u != v)


# self-test of the Sturm counter on (x-1)(x-2)(x-3) = x^3-6x^2+11x-6
_cub = sturm_chain([F(-6), F(11), F(-6), F(1)])
need(variations(_cub, F(0)) - variations(_cub, F(4)) == 3, "Sturm self-test (0,4]")
need(variations(_cub, F(3, 2)) - variations(_cub, F(5, 2)) == 1, "Sturm self-test (3/2,5/2]")
need(variations(_cub, F(7, 2)) - variations(_cub, F(5)) == 0, "Sturm self-test (7/2,5]")
P = [F(c) for c in reversed(PL_C)]
ch = sturm_chain(P)
need(len(ch[-1]) == 1 and ch[-1][0] != 0, "P_L square-free (last Sturm term constant)")
A0, B0 = F(46755, 10000), F(46756, 10000)
LO, HI = F(467553009, 10 ** 8), F(467553010, 10 ** 8)
for x in (A0, B0, LO, HI):
    need(pev(P, x) != 0, "P_L nonzero at bracket endpoint %s" % x)
n_wide = variations(ch, A0) - variations(ch, B0)
n_narrow = variations(ch, LO) - variations(ch, HI)
need(n_wide == 1, "exactly one root of P_L in (4.6755, 4.6756]")
need(n_narrow == 1, "exactly one root of P_L in (LO, HI]")
need(pev(P, LO) * pev(P, HI) < 0, "sign change of P_L on [LO, HI]")
need(A0 < LO and HI < B0, "narrow bracket inside wide bracket")
arch = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
Udec = F(arch["L"])
need(LO < Udec < HI, "archive 60-digit U lies in (LO, HI)")
PSI0 = F(1, 70000)
need(HI * (1 + PSI0) <= V, "HI*(1+1/70000) <= V")
print("A: Sturm chain length %d; roots of P_L in (4.6755,4.6756]: %d, in (%s,%s]: %d"
      % (len(ch), n_wide, LO, HI, n_narrow))
print("A: U <= %s ; HI*(1+1/70000) = %.10f <= V = %s ; V/HI - 1 = %.4e (float, info)"
      % (HI, float(HI * (1 + PSI0)), V, float(V / HI - 1)))

# ---------------------------------------------------------------- Part B
def h(n, e1):  # support function of R_theta Q in direction n, e1 = (c, s)
    c, s = e1
    return (abs(n[0] * c + n[1] * s) + abs(-n[0] * s + n[1] * c)) / 2


def check_packing(sq, L, label):
    """sq: list of ((x,y),(c,s)) exact. Returns (min vertex slack, min pair margin)."""
    need(len(sq) == 17, label + ": 17 squares")
    mins = None
    for (x, y), (c, s) in sq:
        need(c * c + s * s == 1, label + ": exact rotation")
        for al in (F(1, 2), F(-1, 2)):
            for be in (F(1, 2), F(-1, 2)):
                vx = x + al * c - be * s
                vy = y + al * s + be * c
                m = min(vx, vy, L - vx, L - vy)
                need(m >= 0, label + ": vertex containment")
                mins = m if mins is None else min(mins, m)
    minm = None
    for i in range(17):
        for j in range(i + 1, 17):
            (ai, ei), (aj, ej) = sq[i], sq[j]
            d = (aj[0] - ai[0], aj[1] - ai[1])
            best = None
            for (c, s) in (ei, ej):
                for n in ((c, s), (-s, c)):
                    thr = h(n, ei) + h(n, ej)
                    val = abs(n[0] * d[0] + n[1] * d[1]) - thr  # sigma absorbed
                    best = val if best is None else max(best, val)
            need(best >= 0, label + ": pair (%d,%d) separated" % (i, j))
            minm = best if minm is None else min(minm, best)
    return mins, minm


inp = os.path.join(HERE, "inputs", "e1_rational_at_V.532630f.json")
need(blob_sha1(inp) == "961547fb9edaddc4cffdcad6ba379d9af2a28cd6", "input blob id 961547f")
d = json.load(open(inp))
need(F(d["L"]) == V, "E1_V file has L = V")
base = [((F(s["x"]), F(s["y"])), (F(s["cos"]), F(s["sin"]))) for s in d["squares"]]
m = (V / 2, V / 2)

R90 = ((F(0), F(-1)), (F(1), F(0)))
I2 = ((F(1), F(0)), (F(0), F(1)))
MX = ((F(-1), F(0)), (F(0), F(1)))  # x -> V - x about the centre


def mul(A, B):
    return tuple(tuple(sum(A[r][k] * B[k][col] for k in range(2)) for col in range(2)) for r in range(2))


def app(A, v):
    return (A[0][0] * v[0] + A[0][1] * v[1], A[1][0] * v[0] + A[1][1] * v[1])


def image(A, pk):
    out = []
    for (a, e) in pk:
        p = app(A, (a[0] - m[0], a[1] - m[1]))
        out.append(((m[0] + p[0], m[1] + p[1]), app(A, e)))
    return out


def dihedral():
    rots = [I2]
    for _ in range(3):
        rots.append(mul(R90, rots[-1]))
    return [(r, +1) for r in rots] + [(mul(r, MX), -1) for r in rots]


def same_mod_quarter(e, f):  # direction f equals a quarter-turn of direction e
    x = e
    for _ in range(4):
        if x == f:
            return True
        x = (-x[1], x[0])
    return False


# negative controls: the packing checker must reject an overlap and an escape
#   overlap: square 1 moved onto square 0's centre; escape: square 0's centre at x = 0
BAD = {"overlap": [base[0], (base[0][0], base[1][1])] + base[2:],
       "escape": [((F(0), base[0][0][1]), base[0][1])] + base[1:]}
for lab in ("overlap", "escape"):
    _sink = []
    check_packing(BAD[lab], V, lab)
    caught = len(_sink)
    _sink = None
    need(caught > 0, "negative control '%s' rejected" % lab)
    print("B: negative control '%s': checker reports %d violation(s), as required" % (lab, caught))
s0, m0 = check_packing(base, V, "E1_V")
print("B: E1_V admissible at L=V: min vertex slack %.3e, min pair margin %.3e (float display of exact values)"
      % (float(s0), float(m0)))
for k, (A, eps) in enumerate(dihedral()):
    img = image(A, base)
    sl, mg = check_packing(img, V, "D4 image %d" % k)
    for (a, e), (a2, e2) in zip(base, img):
        need(same_mod_quarter((e[0], eps * e[1]), e2), "D4 image %d: angle = eps*theta mod pi/2" % k)
print("B: all 8 images under the symmetries of [0,V]^2 admissible at L=V; angle vectors = +-theta mod pi/2")

tp = F(1, 10 ** 6)
cp, sp_ = (1 - tp * tp) / (1 + tp * tp), 2 * tp / (1 + tp * tp)
RPSI = ((cp, -sp_), (sp_, cp))
need(cp * cp + sp_ * sp_ == 1, "exact rotation psi")
for lab, A in (("rotation psi", RPSI), ("rotation psi o reflection", mul(RPSI, MX))):
    img = image(A, base)
    sl, mg = check_packing(img, V, lab)
    nd = not any(same_mod_quarter((e[0], eps * e[1]), e2)
                 for eps in (1, -1) for (e, e2) in [(base[0][1], img[0][1])])
    need(nd, lab + ": square 0's angle is not a dihedral image (non-dihedral motion)")
    print("B: %s (psi = 2 atan 1e-6 ~ %.3e rad): admissible at L=V, min vertex slack %.3e"
          % (lab, 2 * math.atan(1e-6), float(sl)))

# ---------------------------------------------------------------- Part C (discovery)
def width_after_rotation(psi):
    xs, ys = [], []
    for s in arch["squares"]:
        x, y, c, sn = (float(F(s[k])) for k in ("x", "y", "cos", "sin"))
        for al in (0.5, -0.5):
            for be in (0.5, -0.5):
                vx, vy = x + al * c - be * sn, y + al * sn + be * c
                xs.append(math.cos(psi) * vx - math.sin(psi) * vy)
                ys.append(math.sin(psi) * vx + math.cos(psi) * vy)
    return max(max(xs) - min(xs), max(ys) - min(ys))


Vf = float(V)
def fits(p):
    return width_after_rotation(p) <= Vf


lo_, hi_ = 0.0, 1e-3
for sgn in (1, -1):
    a_, b_ = 0.0, 1e-3
    for _ in range(60):
        mid = (a_ + b_) / 2
        if fits(sgn * mid):
            a_ = mid
        else:
            b_ = mid
    print("C (float, discovery): rotated archive E1 fits [0,V]^2 for psi up to ~%+.3e rad in direction %+d"
          % (sgn * a_, sgn))

print("RF CHECK PASS" if ok else "RF CHECK FAIL")
sys.exit(0 if ok else 1)
