#!/opt/homebrew/bin/python3
"""rs_constants.py -- resolver's own exact check for objection CONSTANTS
(xaudit-closure-writeup against closure-writeup/FIFTEEN_CORE_CLOSURE.tex, lines 80-85, 975-976).

Own code.  Nothing is imported from closure_constants.py (author) or xc_constants.py (auditor).
fractions.Fraction and integers only; no floats anywhere; sqrt2 only via exact squares.

What is checked here, and how it is a proof:
  * numerical (in)equalities between rational constants: exact comparison;
  * polynomial identities: exact evaluation at more distinct points than the degree
    (univariate), or on a product grid with more points per variable than the degree in
    that variable (multivariate).  A nonzero polynomial of degree <= n in one variable has
    at most n roots, so vanishing at n+1 points proves the identity.  Identities that hold
    only on the unit circle a^2+c^2 = 1 are checked through the rational parametrisation
    a = 2m/(1+m^2), c = (1-m^2)/(1+m^2); after multiplying by the nonvanishing (1+m^2)^K the
    difference is a polynomial in m whose degree bound is stated per identity;
  * the X-mode component-end orderings and G_{k+-1} identities: E_L, E_R, P^+-_k are affine
    in k and every k in the finite range used is checked, at s = 3937/4000, at
    s' = 12303/12500 (TeX Theorem JX, alternative scale) and in R-mode (iota = delta0 = 0).
  * analytic facts (the series inequalities, derivative formulas) are PROVED in REPORT.txt;
    this script checks only their arithmetic consequences.  That split is stated per check.

Replay (from the repository root or anywhere):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/xaudit-closure-writeup-fw5f0/rs_constants.py
Expected last line: RS-CONSTANTS PASS (<n> checks)
Writes out/rs_constants.json (small) next to this script.
"""
import hashlib
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
TEX = os.path.join(ROOT, 'teams/team-a/runs/20260923-01/closure-writeup/FIFTEEN_CORE_CLOSURE.tex')
E1 = os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')

N = [0]
BAD = []
GROUPS = {}
MARGINS = {}


def ok(cond, group, msg):
    N[0] += 1
    GROUPS[group] = GROUPS.get(group, 0) + 1
    if not cond:
        BAD.append('%s: %s' % (group, msg))
        print('FAIL', group, msg)


def uni_identity(group, name, diff, deg, pts):
    """diff(m) is (lhs - rhs) evaluated exactly; its numerator (after clearing a nonvanishing
    denominator) has degree <= deg.  Vanishing at deg+1 distinct points proves diff == 0."""
    pts = list(dict.fromkeys(pts))
    ok(len(pts) >= deg + 1, group, name + ': enough distinct points')
    ok(all(diff(p) == 0 for p in pts), group, name)


def grid_identity(group, name, diff, degs, axes):
    """diff(*vars) polynomial with degree <= degs[i] in variable i; product grid with
    > degs[i] distinct values per variable proves diff == 0."""
    for dg, ax in zip(degs, axes):
        ok(len(set(ax)) >= dg + 1, group, name + ': enough grid values')
    import itertools
    ok(all(diff(*p) == 0 for p in itertools.product(*axes)), group, name)


def sq_lt2(x):   # x < sqrt2 for x >= 0
    return x >= 0 and x * x < 2


def sq_gt2(x):   # x > sqrt2 for x >= 0
    return x >= 0 and x * x > 2


PTS = [Fr(i, 7) for i in range(-20, 21)]          # 41 distinct rationals
MPTS = [Fr(i, 97) for i in range(0, 41)]          # 41 distinct m in [0, 40/97], 40/97 < sqrt2-1

# --------------------------------------------------------------------------------------
# A. Setting constants (TeX lines 69-80) and their printed values
# --------------------------------------------------------------------------------------
V = Fr(11689, 2500)
s = Fr(3937, 4000)
gam = V - 4
d = V - 4 * s
D = s + d
h = s - d
iota = (1 - s) / 2
sig0 = 1 - d / 64
del0 = sig0 - s
G = 'A-setting'
ok(gam == Fr(1689, 2500), G, 'gamma = 1689/2500')
ok(d == Fr(3693, 5000), G, 'd = 3693/5000')
ok(D == Fr(34457, 20000), G, 'D = 34457/20000')
ok(h == Fr(4913, 20000), G, 'h = 4913/20000')
ok(iota == Fr(63, 8000), G, 'iota = 63/8000')
ok(del0 == Fr(1347, 320000) and del0 > 0, G, 'delta0 = 1347/320000 > 0')
ok(gam + d == Fr(7071, 5000), G, 'gamma + d = 7071/5000')
ok((gam + d) ** 2 == Fr(49999041, 25000000) and (gam + d) ** 2 < 2, G, '(gamma+d)^2 = 49999041/25000000 < 2')
eps_lo, eps_hi = Fr(1356, 10 ** 8), Fr(1357, 10 ** 8)
ok(sq_lt2(gam + d + eps_lo) and sq_gt2(gam + d + eps_hi), G, 'eps = sqrt2-gamma-d in (1.356e-5, 1.357e-5)')
ok(0 < d < s < 1 and 4 < V < 5 and 4 * s < V < 5 * s, G, '0<d<s<1, 4<V<5, 4s<V<5s')
ok(V == 4 + gam and V - 3 == gam + 1, G, '4 + gamma = V (TA1(a)); V - 3 = gamma + 1 (cor:pin(c))')
ok(V > Fr(73, 16), G, 'V > 73/16')
# printed fractions actually present in the TeX (guards against a typo in the printed value)
tex_bytes = open(TEX, 'rb').read()
tex = tex_bytes.decode('utf-8')
for frag in [r'\tfrac{11689}{2500}', r'\tfrac{1689}{2500}', r'\tfrac{3937}{4000}', r'\tfrac{3693}{5000}',
             r'\tfrac{34457}{20000}', r'\tfrac{4913}{20000}', r'\tfrac{63}{8000}', r'\tfrac{1347}{320000}',
             '7071/5000', '49999041/25000000', '1548095/1572864', '451/196608000', '41422/100000',
             '7071/10000', '12303/12500']:
    ok(frag in tex, 'A-tex-printed', 'TeX prints ' + frag)

# --------------------------------------------------------------------------------------
# B. Lemma core (TeX 156-163): series bounds (proved in REPORT.txt, section P1) -> arithmetic
# --------------------------------------------------------------------------------------
G = 'B-taylor'
x = Fr(1, 64)
y = 2 * x
# P1 (proved in the report for all x, y >= 0): cos x >= 1 - x^2/2 ; sin x >= x - x^3/6 ; sin y <= y
L3 = (1 - x ** 2 / 2) + (x - x ** 3 / 6) - y
ok(L3 == Fr(1548095, 1572864), G, 'three-term lower bound value 1548095/1572864')
ok(L3 - s == Fr(451, 196608000) and L3 > s, G, 'margin 451/196608000 > 0')
ok(Fr(451, 196608000) > Fr(229, 10 ** 8) and Fr(451, 196608000) < Fr(230, 10 ** 8), G, '451/196608000 ~ 2.3e-6 (TeX line 212)')
# P1' (proved in the report): cos x >= 1-x^2/2+x^4/24-x^6/720, sin x >= x-x^3/6+x^5/120-x^7/5040,
#                             sin y <= y-y^3/6+y^5/120 ; and the matching upper bounds for an enclosure
cos_lo = 1 - x ** 2 / 2 + x ** 4 / 24 - x ** 6 / 720
cos_hi = 1 - x ** 2 / 2 + x ** 4 / 24
sin_lo = x - x ** 3 / 6 + x ** 5 / 120 - x ** 7 / 5040
sin_hi = x - x ** 3 / 6 + x ** 5 / 120
s2_lo = y - y ** 3 / 6 + y ** 5 / 120 - y ** 7 / 5040
s2_hi = y - y ** 3 / 6 + y ** 5 / 120
ell_lo = cos_lo + sin_lo - s2_hi
ell_hi = cos_hi + sin_hi - s2_lo
ok(ell_lo <= ell_hi, G, 'enclosure consistent')
ok(ell_lo - s > Fr(738, 10 ** 8), G, 'sharper: l(1/64) - s > 7.38e-6')
ok(ell_hi - s < Fr(739, 10 ** 8), G, 'and l(1/64) - s < 7.39e-6 (the sharper margin is tight to 1e-8)')
ok(ell_lo >= L3, G, 'sharper lower bound dominates the three-term one')
MARGINS['l(1/64)-s in'] = [str(ell_lo - s), str(ell_hi - s)]
# W2 uses sin(1/64) <= 1/64 (P1(i)) and |sin theta| <= sin(1/64) for |theta| <= 1/64 (sin increasing on [0,pi/2])
ok(sin_hi <= x, G, 'consistency: upper bound for sin(1/64) is <= 1/64')

# --------------------------------------------------------------------------------------
# C. Algebraic identities behind the chord profile, the core lemma and the rows
#    (the objection's 'chord >= 1 threshold identity' is C4/C5)
# --------------------------------------------------------------------------------------
G = 'C-identities'


def ac(m):
    q = 1 + m * m
    return 2 * m / q, (1 - m * m) / q            # a = sin t, c = cos t, m = tan(t/2)


# C1 circle: a^2 + c^2 = 1  [numerator 4m^2 + (1-m^2)^2 - (1+m^2)^2, degree <= 4]
uni_identity(G, 'a^2+c^2 = 1 (parametrisation)', lambda m: ac(m)[0] ** 2 + ac(m)[1] ** 2 - 1, 4, MPTS)
# C2 sin2t = 2ac = w^2 - 1 on the circle  [(1+m^2)^2 * diff has degree <= 4]
uni_identity(G, '2ac = w^2 - 1 (so K = (w^2-1)/2, l = w - (w^2-1))',
             lambda m: 2 * ac(m)[0] * ac(m)[1] - ((ac(m)[0] + ac(m)[1]) ** 2 - 1), 4, MPTS)
# C3 w*l = 1 - (w-1)^2 (w+1) with l = w - (w^2-1): cubic in w
uni_identity(G, 'w*l = 1 - (w-1)^2 (w+1)', lambda w: w * (w - (w * w - 1)) - (1 - (w - 1) ** 2 * (w + 1)), 3, PTS)
# C4 threshold: w/2 - K = l/2 with l = a + c - 2ac, as a polynomial identity in (a, c) (degree <= 1 each)
grid_identity(G, 'w/2 - K = l/2 (chord >= 1 threshold)',
              lambda a, c: (a + c) / 2 - a * c - (a + c - 2 * a * c) / 2, (1, 1), (PTS[:4], PTS[4:8]))
# C5 the threshold lies in the sloped regime: l/2 - (c-a)/2 = a(1-c)   (so >= 0 for 0 <= a, c <= 1)
grid_identity(G, 'l/2 - (c-a)/2 = a(1-c)',
              lambda a, c: (a + c - 2 * a * c) / 2 - (c - a) / 2 - a * (1 - c), (1, 1), (PTS[:4], PTS[4:8]))
# C6 super-level sets: w/2 - zK - (c-a)/2 = a(1 - zc)  (degree <= 1 in each of a, c, z)
grid_identity(G, 'w/2 - zK - (c-a)/2 = a(1 - z c)',
              lambda a, c, z: (a + c) / 2 - z * a * c - (c - a) / 2 - a * (1 - z * c), (1, 1, 1),
              (PTS[:3], PTS[3:6], PTS[6:9]))
# C7 length of {chord > z}: 2(w/2 - zK) = w - z(w^2-1) on the circle  [(1+m^2)^2*diff: deg <= 4 in m, <= 1 in z]
grid_identity(G, '2(w/2 - zK) = f_z = w - z(w^2-1)',
              lambda m, z: 2 * ((ac(m)[0] + ac(m)[1]) / 2 - z * ac(m)[0] * ac(m)[1])
              - ((ac(m)[0] + ac(m)[1]) - z * ((ac(m)[0] + ac(m)[1]) ** 2 - 1)), (4, 1), (MPTS[:8], PTS[:3]))
# C8 chord profile, sloped part: (1/2 - c e)/a - (-1/2 + a e)/c = (w/2 - e)/K on the circle
#    [(1+m^2)^k * a c * diff: degree <= 6 in m, <= 1 in e]; flat part: second slab has length 1/c.
grid_identity(G, 'sloped chord (1/2-ce)/a - (ae-1/2)/c = (w/2-e)/K',
              lambda m, e: ((Fr(1, 2) - ac(m)[1] * e) / ac(m)[0] - (-Fr(1, 2) + ac(m)[0] * e) / ac(m)[1]
                            - ((ac(m)[0] + ac(m)[1]) / 2 - e) / (ac(m)[0] * ac(m)[1])),
              (6, 1), (MPTS[1:10], PTS[:3]))
# C9 flat/sloped switch: the slab |-a e + c y| <= 1/2 lies inside |c e + a y| <= 1/2 iff |e| <= (c-a)/2:
#    c(-1/2 - c e) - a(-1/2 + a e) = (a - c)/2 - e(a^2+c^2); on the circle = (a-c)/2 - e
grid_identity(G, 'slab comparison c(-1/2-ce) - a(-1/2+ae) = (a-c)/2 - e (circle)',
              lambda m, e: ac(m)[1] * (-Fr(1, 2) - ac(m)[1] * e) - ac(m)[0] * (-Fr(1, 2) + ac(m)[0] * e)
              - ((ac(m)[0] - ac(m)[1]) / 2 - e), (4, 1), (MPTS[:6], PTS[:2]))
# C10 l'(t) = (c-a) - 2(c^2-a^2) = (c-a)(1-2(c+a))   polynomial in (a, c), degree <= 2 each
grid_identity(G, "l'(t) = (c-a)(1-2w)  [d/dt of c + a - 2ac]",
              lambda a, c: (c - a) - 2 * (c * c - a * a) - (c - a) * (1 - 2 * (c + a)), (2, 2), (PTS[:3], PTS[3:6]))
# C11 poke: (w - f)/2 = gamma (w^2-1)/2 = gamma K  (degree <= 2 in w)
uni_identity(G, '(w - f)/2 = gamma K', lambda w: (w - (w - gam * (w * w - 1))) / 2 - gam * (w * w - 1) / 2, 2, PTS)
# C12 poke chord: p(a/c + c/a) = p/(ac) on the circle  [(1+m^2)^2 a c diff: degree <= 4 in m]
uni_identity(G, 'poke chord p(a/c + c/a) = p/K (p = 1)',
             lambda m: ac(m)[0] / ac(m)[1] + ac(m)[1] / ac(m)[0] - 1 / (ac(m)[0] * ac(m)[1]), 4, MPTS[1:])
# C13 boundary columns: (w + f)/2 = w - gamma(w^2-1)/2 (degree 2); concave since coefficient -gamma/2 < 0
uni_identity(G, '(w+f)/2 = w - gamma(w^2-1)/2', lambda w: (w + (w - gam * (w * w - 1))) / 2 - (w - gam * (w * w - 1) / 2), 2, PTS)
# C14 w(m) = (1+2m-m^2)/(1+m^2): numerator of dw/dm = -2(m^2+2m-1)  (degree <= 3)
uni_identity(G, "dw/dm numerator = -2(m^2+2m-1)",
             lambda m: (2 - 2 * m) * (1 + m * m) - (1 + 2 * m - m * m) * (2 * m) + 2 * (m * m + 2 * m - 1), 3, PTS)
uni_identity(G, 'w(m) = a + c', lambda m: (1 + 2 * m - m * m) / (1 + m * m) - (ac(m)[0] + ac(m)[1]), 2, MPTS)
# C15 sigma0 = s + delta0, and W3/W4 chains: iota + k sigma0 = P^-_k ; V - s - iota - (3-k) sigma0 = P^+_k
ok(sig0 == s + del0, G, 'sigma0 = s + delta0')

# --------------------------------------------------------------------------------------
# D. Numerical inequalities of the proof sketches
# --------------------------------------------------------------------------------------
G = 'D-inequalities'
ok(2 * gam > 1, G, "2gamma > 1: f'(w) = 1 - 2 gamma w < 0 on w >= 1")
ok(sq_lt2(gam + d), G, 'd < sqrt2 - gamma = f(sqrt2) <= f_j (lem:profile)')
ok(h < d, G, 'h < d (types (a))')
ok(h < s, G, 'h < s: a core endpoint equals a+ks, a in I, for at most one k (C3: at most 30 phases)')
ok(D - 2 * d == h, G, 'D - 2d = h (TA1(c))')
ok(V - 4 * s == d, G, 'band complement pieces have length d; last piece [4s, V)')
ok(sq_lt2(1 + gam / 2), G, 'sqrt2 - gamma/2 > 1 (boundary columns; value 1 at w = 1)')
ok(s < 1, G, '(w+f)/2 >= 1 > s')
ok(gam < 1, G, 'gamma K < min(a, c): gamma a c < a <=> gamma c < 1, gamma a c < c <=> gamma a < 1')
ok(64 * (1 - d) > 16 and 16 > V, G, 'W2: 64(1-d) > 16 > V')
ok(V - 2 - 2 * s == Fr(7071, 10000) and 2 * 7071 ** 2 == 99998082 and 2 * 7071 ** 2 < 10 ** 8, G,
   'lem:corner: sqrt2 (V-2-2s) < 1, so w(V-2-2s) < 1')
ok(2 + gam - 2 * s == (gam + d) / 2 and 2 * s + d - 2 == (gam + d) / 2, G, 'Lemma 6: 2+gamma-2s = 2s+d-2 = (gamma+d)/2')
ok(2 * ((gam + d) / 2) ** 2 < 1, G, 'Lemma 6: sqrt2 (gamma+d)/2 < 1')
ok(V / 2 == 2 * s + d / 2 == 2 + gam / 2, G, 'V/2 = 2s + d/2 = 2 + gamma/2')
MMAX = Fr(41422, 100000)
ok((1 + MMAX) ** 2 > 2, G, 'MMAX > sqrt2 - 1 = tan(pi/8), so m in [0, MMAX] covers t in [0, pi/4]')
for j in range(4):
    ok(j * s + d - (j + gam) == (4 - j) * (1 - s) and (j + 1) * s <= j + 1, G, 'C_%d inside B_%d' % (j, j))
# lem:gaps counterexample to the unrepaired wording (TeX 208): E=(10,11), L=9/2, gamma=1/2
Lg = Fr(9, 2)
ok(all(not (j <= 10 and 11 <= j + (Lg - 4)) for j in range(5)), G, 'E=(10,11) lies in no H_j at L=9/2')

# --------------------------------------------------------------------------------------
# E. X-mode component ends, G_{k+-1} end identities, Pin rows, Prop G', rows (W5)
#    checked at s (official), at s' (TeX thm:JX alternative scale) and in R-mode
# --------------------------------------------------------------------------------------


def x_mode(tag, s_, io, de, xmode=True):
    d_ = V - 4 * s_
    h_ = s_ - d_
    sg = s_ + de
    Pm = lambda k: k * s_ + io + k * de
    Pp = lambda k: k * s_ + d_ - io - (3 - k) * de
    EL = lambda k: k * s_ + io + (k - 1) * de
    ER = lambda k: (k + 1) * s_ + d_ - io - (2 - k) * de
    G = 'E-' + tag
    mins = {}

    def rec(key, val):
        mins[key] = val if key not in mins else min(mins[key], val)

    for k in range(4):
        # W3 chain from the walls: iota + k sigma0 and V - s - iota - (3-k) sigma0
        ok(io + k * sg == Pm(k) and V - s_ - io - (3 - k) * sg == Pp(k), G, 'W3 chain identities k=%d' % k)
    for i in (1, 2, 3):
        ok(io + (i - 1) * sg == (i - 1) * s_ + io + (i - 1) * de and V - s_ - io - (3 - i) * sg == i * s_ + d_ - io - (3 - i) * de,
           G, 'W4(iii) chain identities i=%d' % i)
    for k in (1, 2, 3):
        # left end E_L(k): strictly inside ((k-1)s+d, ks+d]; strict on both sides
        ok((k - 1) * s_ + d_ < EL(k) and EL(k) <= k * s_ + d_, G, 'E_L(%d) in ((k-1)s+d, ks+d]' % k)
        rec('E_L - ((k-1)s+d)', EL(k) - ((k - 1) * s_ + d_))
        rec('ks+d - E_L', k * s_ + d_ - EL(k))
        # G_{k-1} identities: right end = E_L(k); left end <= (k-1)s+d
        ok(Pm(k - 1) + s_ == EL(k), G, 'G_{k-1} right end P^-_{k-1}+s = E_L(%d)' % k)
        ok(Pp(k - 1) <= (k - 1) * s_ + d_, G, 'G_{k-1} left end P^+_{k-1} <= (k-1)s+d, k=%d' % k)
        # row-r core k lower bound (W4(iii), i=k) + s = E_L(k); rows below (W5, l = k-1) same number
        ok((k - 1) * s_ + io + (k - 1) * de + s_ == EL(k), G, 'W4(iii)/W5 lower bound + s = E_L(%d)' % k)
        if not xmode:
            continue
        # Prop G'(a): (ks, E_L(k)) needs P^+_{k-1} < ks and the covered length iota+(k-1)delta0 > 0
        ok(Pp(k - 1) < k * s_ and EL(k) - k * s_ == io + (k - 1) * de and io + (k - 1) * de > 0, G, "Prop G'(a) k=%d" % k)
        # Prop G'(b): (P^+_k, ks+d) needs P^-_k + s > ks + d and covered length iota+(3-k)delta0 > 0
        ok(Pm(k) + s_ > k * s_ + d_ and k * s_ + d_ - Pp(k) == io + (3 - k) * de and io + (3 - k) * de > 0, G, "Prop G'(b) k=%d" % k)
    for k in (0, 1, 2):
        ok((k + 1) * s_ <= ER(k) and ER(k) < (k + 2) * s_, G, 'E_R(%d) in [(k+1)s, (k+2)s)' % k)
        rec('E_R - (k+1)s', ER(k) - (k + 1) * s_)
        rec('(k+2)s - E_R', (k + 2) * s_ - ER(k))
        ok(Pp(k + 1) == ER(k), G, 'G_{k+1} left end P^+_{k+1} = E_R(%d)' % k)
        ok(Pm(k + 1) + s_ >= (k + 2) * s_, G, 'G_{k+1} right end P^-_{k+1}+s >= (k+2)s, k=%d' % k)
        # row-r core k+1 upper bound (W4(iii), i=k+1) = E_R(k); rows above (W5, l=k+1) same number
        ok((k + 1) * s_ + d_ - io - (3 - (k + 1)) * de == ER(k), G, 'W4(iii)/W5 upper bound = E_R(%d)' % k)
    for k in (1, 2):
        # Cki right part (ks+b, (k+1)s) in G_k and in Pin core k+1 = (ks+b, (k+1)s+b), all b in (d, s)
        ok(Pp(k) <= k * s_ + d_ and Pm(k) + s_ >= (k + 1) * s_, G, 'Cki: G_k contains (ks+b,(k+1)s) for b>d, k=%d' % k)
        # Ckf left part (max((k-1)s+b, P^+_k), ks+b) nonempty and inside G_k and Pin core k=((k-1)s+b, ks+b)
        if xmode:
          ok(Pp(k) < k * s_ + d_ and Pm(k) + s_ >= k * s_ + s_, G, 'Ckf: left part nonempty, in G_k, k=%d' % k)
    # W3 consistency (information): P^-_k <= P^+_k, i.e. d - 2 iota - 3 delta0 >= 0
    ok(all(Pm(k) <= Pp(k) for k in range(4)), G, 'P^-_k <= P^+_k (W3 bounds consistent)')
    # the point ks+a, a in (d, s), lies strictly inside every component (Ck const): E_L(k) <= ks+d, (k+1)s <= E_R(k)
    ok(h_ > 0, G, 'I = (d, s) nonempty')
    return {k: str(v) for k, v in mins.items()}


MARGINS['X-mode s'] = x_mode('X-s', s, iota, del0)
sp = Fr(12303, 12500)
dp = V - 4 * sp
iop = (1 - sp) / 2
dep = (1 - dp / 64) - sp
MARGINS["X-mode s'"] = x_mode("X-s'", sp, iop, dep)
MARGINS['R-mode s'] = x_mode('R-s', s, Fr(0), Fr(0), xmode=False)
# R-mode: strictness of the far side of each end at iota = delta0 = 0 (E_L(k) = ks, E_R(k) = (k+1)s+d)
G = 'E-R-s'
for k in (1, 2, 3):
    ok((k - 1) * s + d < k * s, G, 'R-mode: C_{k-1} = ((k-1)s+d, ks) nonempty, k=%d' % k)

# s' constants (TeX thm:JX at s' and the s'-witness remark)
G = "F-sprime"
ok(iop == Fr(197, 25000) and dep == Fr(27, 6400) and dep > 0, G, "iota' = 197/25000, delta0' = 27/6400 > 0")
ok(sp <= L3, G, "s' <= 1548095/1572864 <= l(1/64)")
ok(sq_gt2(gam + dp), G, "(gamma+d')^2 > 2: R typing by length fails at s'")
ok(sq_lt2(gam + dp - iop), G, "d' - iota' < sqrt2 - gamma: X typing (Prop G' remark) holds at s'")
ok(sp - dp < dp - iop, G, "h' < d' - iota' (segment lemma at s')")
ok(64 * (1 - dp) > V, G, "64(1-d') > V (W2 at s')")
ok(sp < 1, G, "(w+f)/2 >= 1 > s'")
ok(sq_lt2(gam + d - iota + iota) and sq_lt2(d - iota + gam), G, 'Prop G remark at s: fat length - (d - iota) > iota iff eps > 0')

# --------------------------------------------------------------------------------------
# G. Negative control: E1 is an actual packing at U < V; nothing here excludes anything
# --------------------------------------------------------------------------------------
G = 'G-E1'
e1 = json.load(open(E1))
LE1 = Fr(str(e1['L']))
ok(Fr(467553009, 10 ** 8) < LE1 < Fr(467553010, 10 ** 8), G, 'L_E1 in (4.67553009, 4.67553010) (TeX line 910)')
ok(V - LE1 > Fr(699, 10 ** 7) and V - LE1 < Fr(700, 10 ** 7), G, 'V - L_E1 in (6.99e-5, 7.00e-5): E1 at U < V')

out = {
    'script': 'rs_constants.py',
    'tex_sha256': hashlib.sha256(tex_bytes).hexdigest(),
    'checks': N[0],
    'groups': GROUPS,
    'failures': BAD,
    'margins': MARGINS,
}
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
with open(os.path.join(HERE, 'out', 'rs_constants.json'), 'w') as fh:
    json.dump(out, fh, indent=1, sort_keys=True)
print('groups:', ', '.join('%s=%d' % kv for kv in sorted(GROUPS.items())))
print('TeX sha256:', out['tex_sha256'][:16], '...')
print('checks:', N[0])
print('RS-CONSTANTS PASS (%d checks)' % N[0] if not BAD else 'RS-CONSTANTS FAIL %s' % BAD)
sys.exit(0 if not BAD else 1)
