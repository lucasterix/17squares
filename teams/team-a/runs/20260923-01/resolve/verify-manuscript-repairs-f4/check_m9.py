#!/opt/homebrew/bin/python3
"""Exact checks for the resolution of manuscript item M9 (lem:corner, SOLUTION.tex 1359-1386).

Author: resolver verify-manuscript-repairs-f4 (Team A, run 20260923-01). Standard library only.
All checks marked [EXACT] use fractions.Fraction and are exact. Checks marked [SAMPLE] are exact
evaluations at finitely many points; they corroborate, they are not continuum proofs.
The analytic proof is in REPORT.txt / RESOLUTION.txt; this file checks its constants, identities,
vertex/chord formulas and the reality of the three gaps.
Replay: /opt/homebrew/bin/python3 check_m9.py   (never with -O)
"""
from fractions import Fraction as F
from itertools import product
import json, os, sys

FAILS = []
NCHK = [0]


def check(cond, label):
    NCHK[0] += 1
    if not cond:
        FAILS.append(label)
        print("FAIL", label)


# ---------------------------------------------------------------- constants (manuscript sec:fifteen)
L0 = F(11689, 2500)
s = F(3937, 4000)
d = L0 - 4 * s
g = L0 - 4                      # gamma
D = s + d
h = s - d
check(d == F(3693, 5000), "d value")
check(g == F(1689, 2500), "gamma value")
check(D == F(34457, 20000), "D value")
check(0 < g < 1 and 0 < d < s < 1, "0<gamma<1, 0<d<s<1")

# ---------------------------------------------------------------- [EXACT] constants used in the proof
for r in (1, 2):
    lhs = (r + 1) * s + d - 1 - (r + g)
    check(lhs == (3 - r) * (1 - s) and lhs > 0, f"(r+1)s+d-1-(r+gamma)=(3-r)(1-s)>0, r={r}")
    check((r + 1) * s + d - (r + 2) < 0, f"(r+1)s+d-(r+2)<0, r={r}")
    # the only window [m,m+gamma] meeting (r+gamma, r+2) is m=r+1
    hits = [m for m in range(5) if (m + g > r + g) and (m < r + 2)]
    check(hits == [r + 1], f"unique window meeting (r+gamma,r+2) is m=r+1, r={r}")
check(d - 2 + 2 * s == F(7071, 10000), "d-2+2s = 7071/10000")
check(d - 2 + 2 * s == L0 - 2 - 2 * s, "d-2+2s = L0-2-2s")
check(2 * 7071 ** 2 == 99998082 and 2 * 7071 ** 2 < 10 ** 8, "2*7071^2 = 99998082 < 10^8")
# w <= sqrt2 => (w(d-2+2s))^2 <= 2 (7071/10000)^2 < 1
check(2 * (d - 2 + 2 * s) ** 2 < 1, "w(d-2+2s) < 1 for all w<=sqrt2")
# complement of B in [0,L0] is the five windows [m,m+gamma], m=0..4, with 4+gamma=L0
check(4 + g == L0, "last window ends at L0")

# reflections x -> L0-x: C_k -> C_{3-k}, B -> B
for k in range(4):
    lo, hi = k * s + d, (k + 1) * s
    k2 = 3 - k
    check((L0 - hi, L0 - lo) == (k2 * s + d, (k2 + 1) * s), f"reflection maps C_{k} to C_{k2}")
for j in range(4):
    lo, hi = j + g, j + 1
    j2 = 3 - j
    check((L0 - hi, L0 - lo) == (j2 + g, j2 + 1), f"reflection maps B_{j} to B_{j2}")

# ---------------------------------------------------------------- [EXACT] reality of the gaps
# (i): the chord at u=X has abscissa x_R-X=(k+1)s+d, the (excluded) left endpoint of open C_{k+1}.
for k in (1, 2):
    a = (k + 1) * s + d
    check(not ((k + 1) * s + d < a < (k + 2) * s), f"gap (i): (k+1)s+d not in open C_(k+1), k={k}")
# (ii): X>s-d is compatible with 0<X<=gamma*sigma*c, e.g. Pythagorean c=4/5, sigma=3/5, and t=pi/4.
c, sg = F(4, 5), F(3, 5)
check(g * sg * c > h, "gap (ii): gamma*sigma*c > s-d at (c,sigma)=(4/5,3/5)")
check(g / 2 > h, "gap (ii): gamma/2 > s-d (t=pi/4)")
# small-u chords are then outside C_{k+1}: u < X-(s-d) <=> x_R-u > (k+2)s
X = g * sg * c
for k in (1, 2):
    xR = (k + 1) * s + d + X
    u = (X - h) / 2
    check(0 < u < X - h and xR - u > (k + 2) * s, f"gap (ii): chord at u=(X-h)/2 is right of C_(k+1), k={k}")
# (iii): t=0: w=f=1, so X <= (w-f)/2 = 0 and the corner pair cannot hold.
w0 = F(1)
f0 = w0 - g * (w0 ** 2 - 1)
check(f0 == 1 and (w0 - f0) / 2 == 0, "gap (iii): t=0 gives (w-f)/2=0")
# standing-assumption bound: (w-f)/2 = gamma/2 (w^2-1) = gamma*sigma*c on the unit circle
for (c, sg) in [(F(4, 5), F(3, 5)), (F(12, 13), F(5, 13)), (F(21, 29), F(20, 29))]:
    w = c + sg
    f = w - g * (w * w - 1)
    check((w - f) / 2 == g * sg * c, f"(w-f)/2 = gamma*sigma*c at ({c},{sg})")

# ---------------------------------------------------------------- [EXACT] vertex and chord formulas
def pyth(m, n):
    """Pythagorean (cos, sin) with 0 < sin <= cos."""
    a, b, cc = m * m - n * n, 2 * m * n, m * m + n * n
    c, sg = F(max(a, b), cc), F(min(a, b), cc)
    return c, sg

ANGLES = sorted({pyth(m, n) for m in range(2, 12) for n in range(1, m) if pyth(m, n)[1] > 0})
ANGLES = [a for a in ANGLES if a[0] ** 2 + a[1] ** 2 == 1 and 0 < a[1] <= a[0]]


def square(xc, yc, c, sg, sign):
    """Vertices of (xc,yc)+R_theta[-1/2,1/2]^2 with cos theta=c, sin theta=sign*sg."""
    ct, st = c, sign * sg
    return [(xc + ct * p - st * q, yc + st * p + ct * q)
            for (p, q) in [(F(1, 2), F(1, 2)), (F(-1, 2), F(1, 2)), (F(-1, 2), F(-1, 2)), (F(1, 2), F(-1, 2))]]


def halfplanes(xc, yc, c, sg, sign):
    """Q = {p : |u.(p-a)|<=1/2, |v.(p-a)|<=1/2}, u=(ct,st), v=(-st,ct)."""
    ct, st = c, sign * sg
    return (ct, st), (-st, ct)


def vchord(xc, yc, c, sg, sign, x0):
    """Exact vertical chord of the closed square at abscissa x0 (as [lo,hi]) or None."""
    (u1, u2), (v1, v2) = halfplanes(xc, yc, c, sg, sign)
    lo, hi = None, None
    for (n1, n2) in [(u1, u2), (v1, v2)]:
        # -1/2 <= n1 (x0-xc) + n2 (y-yc) <= 1/2 ; n2 != 0 for 0<t<=pi/4 in both normals
        a = n1 * (x0 - xc)
        b1 = (F(-1, 2) - a) / n2 + yc
        b2 = (F(1, 2) - a) / n2 + yc
        l, hh = min(b1, b2), max(b1, b2)
        lo = l if lo is None else max(lo, l)
        hi = hh if hi is None else min(hi, hh)
    return (lo, hi) if lo <= hi else None


def hchord(xc, yc, c, sg, sign, y0):
    (u1, u2), (v1, v2) = halfplanes(xc, yc, c, sg, sign)
    lo, hi = None, None
    for (n1, n2) in [(u1, u2), (v1, v2)]:
        a = n2 * (y0 - yc)
        b1 = (F(-1, 2) - a) / n1 + xc
        b2 = (F(1, 2) - a) / n1 + xc
        l, hh = min(b1, b2), max(b1, b2)
        lo = l if lo is None else max(lo, l)
        hi = hh if hi is None else min(hi, hh)
    return (lo, hi) if lo <= hi else None


def in_int(pt, xc, yc, c, sg, sign):
    (u1, u2), (v1, v2) = halfplanes(xc, yc, c, sg, sign)
    px, py = pt[0] - xc, pt[1] - yc
    return abs(u1 * px + u2 * py) < F(1, 2) and abs(v1 * px + v2 * py) < F(1, 2)


nchord = 0
for (c, sg) in ANGLES:
    w = c + sg
    tn, ct_ = sg / c, c / sg
    Xmax = g * sg * c
    check(Xmax < sg <= c, f"X<=gamma sigma c<sigma<=c at ({c},{sg})")
    for k, r in product((1, 2), (1, 2)):
        for sign in (+1, -1):
            for (fx, fy) in [(F(1), F(1)), (F(1, 3), F(1)), (F(1), F(1, 7)), (F(1, 2), F(2, 3))]:
                X, Y = fx * Xmax, fy * Xmax
                xc = X + (k + 1) * s + d - w / 2
                yc = Y + (r + 1) * s + d - w / 2
                V = square(xc, yc, c, sg, sign)
                xR = max(p[0] for p in V)
                yT = max(p[1] for p in V)
                Rv = [p for p in V if p[0] == xR]
                Tv = [p for p in V if p[1] == yT]
                if sign > 0:
                    Rexp = (xc + w / 2, yc - (c - sg) / 2)
                    Texp = (xc + (c - sg) / 2, yc + w / 2)
                    yR_formula = Y + (r + 1) * s + d - c
                    xT_formula = X + (k + 1) * s + d - sg
                else:
                    Rexp = (xc + w / 2, yc + (c - sg) / 2)
                    Texp = (xc - (c - sg) / 2, yc + w / 2)
                    yR_formula = Y + (r + 1) * s + d - sg
                    xT_formula = X + (k + 1) * s + d - c
                check(Rexp in Rv and Texp in Tv, f"R,T vertex formulas sign={sign} ({c},{sg})")
                yR, xT = Rexp[1], Texp[0]
                check(yR == yR_formula and xT == xT_formula, "y_R, x_T substitution identities")
                # y_R in (r+gamma, r+2) and x_T in (k+gamma, k+2)
                check(r + g < yR < r + 2 and k + g < xT < k + 2, "y_R in (r+g,r+2), x_T in (k+g,k+2)")
                check(xR == (k + 1) * s + d + X and yT == (r + 1) * s + d + Y, "x_R, y_T identities")
                for uf in (F(1, 5), F(1, 2), F(9, 10), F(1)):
                    u = uf * X
                    ch = vchord(xc, yc, c, sg, sign, xR - u)
                    exp = (yR - u * tn, yR + u * ct_) if sign > 0 else (yR - u * ct_, yR + u * tn)
                    check(ch == exp, f"vertical chord formula sign={sign} u={u}")
                    hc = hchord(xc, yc, c, sg, sign, yT - uf * Y)
                    v = uf * Y
                    hexp = (xT - v * ct_, xT + v * tn) if sign > 0 else (xT - v * tn, xT + v * ct_)
                    check(hc == hexp, f"horizontal chord formula sign={sign} v={v}")
                    # open chord in int Q (midpoint and near-end points)
                    for lam in (F(1, 1000), F(1, 2), F(999, 1000)):
                        yy = exp[0] + lam * (exp[1] - exp[0])
                        check(in_int((xR - u, yy), xc, yc, c, sg, sign), "open vertical chord in int Q")
                    nchord += 1
                    # abscissa x_R-u in C_{k+1} iff u in (max(0,X-(s-d)), X)
                    inC = (k + 1) * s + d < xR - u < (k + 2) * s
                    check(inC == (max(F(0), X - h) < u < X), "C_(k+1) membership criterion")

# ---------------------------------------------------------------- [EXACT] combination identities
# +t: c*(Y - X tan - a1) + sigma*(X - Y cot - a2) = -(a1 c + a2 sigma)  (rational-function identity)
#     a1 c + a2 sigma = (1-s)[(r+1)c+(k+1)sigma] + (c^2+sigma^2) - d(c+sigma)
# -t: sigma*(Y - X cot - b1) + c*(X - Y tan - b2) = -(b1 sigma + b2 c)
# Checked on a full tensor grid of 4 values per variable; after clearing the denominator c*sigma
# each side is a polynomial of degree <= 3 in every variable, so vanishing on the grid proves it.
vals = {
    'c': [F(1, 3), F(2, 5), F(3, 4), F(5, 7)], 'sg': [F(1, 5), F(2, 3), F(4, 9), F(7, 8)],
    'X': [F(0), F(1, 11), F(2, 3), F(-5, 4)], 'Y': [F(1), F(1, 13), F(-2, 7), F(3, 5)],
    'r': [F(0), F(1), F(2), F(7)], 'k': [F(0), F(1), F(2), F(-3)],
    's': [F(0), F(1, 2), F(3937, 4000), F(9, 7)], 'd': [F(0), F(3693, 5000), F(1, 9), F(-2)],
}
ngrid = 0
for c, sg, X, Y, r, k, ss, dd in product(*vals.values()):
    a1 = (r + 1) * (1 - ss) + c - dd
    a2 = (k + 1) * (1 - ss) + sg - dd
    lhs = c * (Y - X * sg / c - a1) + sg * (X - Y * c / sg - a2)
    if lhs != -(a1 * c + a2 * sg):
        FAILS.append("identity +t"); break
    if a1 * c + a2 * sg != (1 - ss) * ((r + 1) * c + (k + 1) * sg) + c * c + sg * sg - dd * (c + sg):
        FAILS.append("identity a1c+a2sg"); break
    b1 = (r + 1) * (1 - ss) + sg - dd
    b2 = (k + 1) * (1 - ss) + c - dd
    lhs2 = sg * (Y - X * c / sg - b1) + c * (X - Y * sg / c - b2)
    if lhs2 != -(b1 * sg + b2 * c):
        FAILS.append("identity -t"); break
    if b1 * sg + b2 * c != (1 - ss) * ((r + 1) * sg + (k + 1) * c) + c * c + sg * sg - dd * (c + sg):
        FAILS.append("identity b1sg+b2c"); break
    ngrid += 1
NCHK[0] += 1

# ---------------------------------------------------------------- [SAMPLE] lemma never violated on a grid
# For each Pythagorean angle, both orientations, k,r in {1,2}, X,Y on a 12x12 grid of (0,gamma sigma c]:
# the two derived window conditions (y_R-X tan >= r+1 and x_T-Y cot >= k+1, or the -t analogues) never
# hold together; the proof shows this for ALL X,Y, this is corroboration only.
nsample, both = 0, 0
for (c, sg) in ANGLES:
    Xmax = g * sg * c
    for k, r in product((1, 2), (1, 2)):
        for i, j in product(range(1, 13), range(1, 13)):
            X, Y = Xmax * i / 12, Xmax * j / 12
            e1 = Y + (r + 1) * s + d - c - X * sg / c >= r + 1
            e2 = X + (k + 1) * s + d - sg - Y * c / sg >= k + 1
            e1m = Y + (r + 1) * s + d - sg - X * c / sg >= r + 1
            e2m = X + (k + 1) * s + d - c - Y * sg / c >= k + 1
            both += (e1 and e2) + (e1m and e2m)
            nsample += 2
check(both == 0, "sample: derived inequalities never hold together")

# ---------------------------------------------------------------- [EXACT, negative control] E1
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.abspath(os.path.join(here, *[os.pardir] * 6))
e1 = json.load(open(os.path.join(root, 'archive', 'legacy_workspace', 'candidate_data.json')))
ntil = 0
for q in e1['squares']:
    ca, sa = abs(F(q['cos'])), abs(F(q['sin']))
    m = min(ca, sa) / max(ca, sa)
    # tan(1/64) < 1/64 + (1/64)^3 ; tan x > x
    big = m > F(1, 64) + F(1, 64) ** 3
    small = m < F(1, 64)
    check(big or small, f"E1 square {q['i']} tilt classified")
    ntil += big
check(ntil == 7, "E1 has 7 tilts > 1/64 rad (Hypothesis fifteen fails; lemma vacuous on E1)")
check(F(e1['L']) < L0, "E1 side U < V = L0")

# ---------------------------------------------------------------- [EXACT, outside M9] margin remark (line 1388)
# sqrt2-(gamma+d) lies in (1.35e-5, 1.36e-5); the manuscript's "approx 1.4e-5" is a 2-digit rounding up.
gd = g + d
check(gd == F(14142, 10000), "gamma+d = 1.4142")
check((gd + F(135, 10 ** 7)) ** 2 < 2 < (gd + F(136, 10 ** 7)) ** 2, "1.35e-5 < sqrt2-(gamma+d) < 1.36e-5")

print(f"angles={len(ANGLES)} chord-checks={nchord} grid-identity-points={ngrid} sample-points={nsample}")
print(f"E1 tilts>1/64: {ntil}")
print(f"checks={NCHK[0]} FAIL={len(FAILS)}")
sys.exit(1 if FAILS else 0)
