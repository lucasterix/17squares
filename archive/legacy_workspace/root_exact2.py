"""FULLY EXACT verification of the 17-square packing.

Everything lives in the number field K = Q[t]/(P_t), P_t irreducible of degree 18,
t0 = the unique real root of P_t in the rational interval [3/8, 1/2] (to be verified).
w = W(t) with W in Q[t] of degree 17 (computed in root_exact.py).

All coordinates, all 272 wall margins and all 136*8*4 separation margins are elements of K.
Sign of an element alpha = N(t0), N in Q[t] of degree < 18:
   alpha = 0  <=>  N = 0  (P_t irreducible, deg N < 18)
   else the sign is found by exact rational bisection of an isolating interval of t0.
No floating point, no interval Newton anywhere.

Output: exact_certificate.txt
"""
import sympy as sp
from fractions import Fraction
import json, sys

t = sp.Symbol('t')
Pt_coeffs = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
Pt = sum(c * t**(18 - i) for i, c in enumerate(Pt_coeffs))
Ptp = sp.Poly(Pt, t)

W = sp.Rational(1, 4958176) * (
    -600151*t**17 - 4615129*t**16 - 14153279*t**15 - 21798257*t**14 - 47351642*t**13
    - 123731249*t**12 - 115522594*t**11 + 14421191*t**10 - 89151527*t**9 + 138987791*t**8
    + 209111141*t**7 + 188406773*t**6 - 23764236*t**5 - 94078031*t**4 - 52665380*t**3
    - 8098075*t**2 + 14926500*t + 3689786)

# ---------------------------------------------------------------- field arithmetic
PtL = [sp.Integer(c) for c in Pt_coeffs]            # leading first, degree 18, monic


def red(expr):
    """reduce a polynomial in t modulo P_t -> sympy Poly of degree < 18"""
    p = sp.Poly(sp.expand(expr), t)
    return sp.rem(p, Ptp, t)


def mul(a, b):
    return red(a.as_expr() * b.as_expr())


def inv(a):
    s_, t_, g = sp.gcdex(a.as_expr(), Pt, t)
    g = sp.expand(g)
    assert g.is_number and g != 0, f"zero divisor: {g}"
    return red(sp.expand(s_ / g))


ZERO = sp.Poly(0, t)
ONE = sp.Poly(1, t)


def K(expr):
    """embed a rational function of t into K"""
    expr = sp.cancel(sp.together(expr))
    num, den = sp.fraction(expr)
    n = red(num)
    d = red(den)
    if d == ONE:
        return n
    return mul(n, inv(d))


# ---------------------------------------------------------------- sign of an element
A0, B0 = Fraction(3, 8), Fraction(1, 2)             # isolating interval for t0
from exactsign import RootSigner
_PT_DESC = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
_RS = RootSigner(_PT_DESC, A0, B0)
assert sp.Poly(Pt, t).count_roots(sp.Rational(3, 8), sp.Rational(1, 2)) == 1, "not isolating"


def coeffs_desc(p):
    return [Fraction(int(sp.numer(c)), int(sp.denom(c))) for c in sp.Poly(p, t).all_coeffs()]


def sign_at_t0(p):
    """SOUND exact sign of p(t0) via exact rational interval Horner (see exactsign.py)."""
    if p.is_zero:
        return 0
    return _RS.sign(coeffs_desc(p.as_expr() if hasattr(p, 'as_expr') else p))


_iso = [A0, B0]   # kept only for the final report line


# ---------------------------------------------------------------- the packing over K
T2 = 1 + t**2
D = t**2 - 2*t - 1
L = K(-(t + 1) * (t + 5) / D)
c = K(-(t - 1) * (t + 1) / T2)
s = K(2 * t / T2)
c7 = K(-(W - 1) * (W + 1) / (W**2 + 1))
s7 = K(2 * W / (W**2 + 1))

x3 = K((t**6 - 12*t**5 - 9*t**4 - 13*t**2 - 4*t - 3) / (2 * T2**2 * D))
y3 = K(-(t**6 + 12*t**5 - 9*t**4 + 16*t**3 + 11*t**2 + 4*t + 5) / (2 * T2**2 * D))
x8 = K(-(t**6 + 4*t**5 + 7*t**4 + 24*t**3 + 11*t**2 + 4*t + 5) / (2 * T2**2 * D))
y8 = K((t**6 - 8*t**5 - 13*t**4 - 16*t**3 - 5*t**2 - 8*t - 7) / (2 * T2**2 * D))
x0 = K(-(3*t**8 - 8*t**6 + 56*t**5 + 30*t**4 + 32*t**3 + 16*t**2 + 8*t + 7) / (2 * T2**3 * D))
y0 = K((t**8 + 4*t**7 - 36*t**6 - 36*t**5 - 18*t**4 - 20*t**3 - 20*t**2 - 12*t - 7) / (2 * T2**3 * D))
x5 = K(-(t**4 + 16*t**3 + 10*t**2 + 8*t + 9) / (2 * T2 * D))
y5 = K((3*t**2 + 2*t + 5) / (2 * T2))
x13 = K((151*t**6 - 1052*t**5 - 2151*t**4 - 2651*t**2 - 948*t - 349) / (250 * T2**2 * D))
y13 = K((125*t**6 - 2052*t**5 + 979*t**4 - 2000*t**3 - 1521*t**2 + 52*t - 375) / (250 * T2**2 * D))
x4 = K(-(21*t**6 + 8*t**5 + 379*t**4 + 600*t**3 + 479*t**2 + 192*t + 121) / (50 * T2**2 * D))
y4 = K((75*t**6 - 308*t**5 - 359*t**4 - 400*t**3 - 159*t**2 - 92*t - 125) / (50 * T2**2 * D))
x7 = K((t**2*W**4 - 6*t**2*W**3 + 4*t**2*W**2 + 10*t**2*W + 3*t**2 - W**4 - 2*W**3
        - 4*W**2 - 2*W - 3) / (2 * (t - 1) * (t + 1) * (W**2 + 1)**2))
y7 = K(-(3*t**4*W**4 - 2*t**4*W**3 - 8*t**4*W**2 - 2*t**4*W + 5*t**4 + 10*t**3*W**4
         + 4*t**3*W**3 + 48*t**3*W**2 + 4*t**3*W + 6*t**3 + 6*t**2*W**4 + 4*t**2*W**3
         + 24*t**2*W**2 + 4*t**2*W + 2*t**2 - 10*t*W**4 - 4*t*W**3 - 16*t*W**2
         - 4*t*W - 6*t - 9*W**4 - 2*W**3 - 16*W**2 - 2*W - 7)
       / (2 * (t - 1) * (t + 1) * (W**2 + 1)**2 * D))
y15 = K(-(t**4 + 14*t**3 + 6*t**2 - 6*t - 7) / (2 * (t - 1) * (t + 1) * D))
x10 = K((2*t**3 + 7*t**2 + 2*t + 3) / (2 * T2))

H = K(sp.Rational(1, 2))
SQ = [
    (x0, y0, c, s),
    (H, L - H, ONE, ZERO),
    (H, H, ONE, ZERO),
    (x3, y3, c, s),
    (x4, y4, c, s),
    (x5, y5, c, s),
    (H, 3 * H, ONE, ZERO),
    (x7, y7, c7, s7),
    (x8, y8, c, s),
    (3 * H, H, ONE, ZERO),
    (x10, L - H, ONE, ZERO),
    (L - H, H, ONE, ZERO),
    (L - 3 * H, H, ONE, ZERO),
    (x13, y13, c, s),
    (L - H, L - H, ONE, ZERO),
    (H, y15, ONE, ZERO),
    (L - H, 3 * H, ONE, ZERO),
]

print("field embedding done", flush=True)

# unit vectors exact?
for j, (X, Y, C, S) in enumerate(SQ):
    r = red((mul(C, C) + mul(S, S) - ONE).as_expr())
    assert r.is_zero, f"sq{j}: c^2+s^2 != 1"
print("c^2+s^2 = 1 exactly for all 17 squares", flush=True)


def verts(q):
    X, Y, C, S = q
    out = []
    for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        ux, uy = C, S
        vx, vy = -S, C
        out.append((X + (e1 * ux + e2 * vx) / 2, Y + (e1 * uy + e2 * vy) / 2))
    return [(red(a.as_expr()), red(b.as_expr())) for a, b in out]


V = [verts(q) for q in SQ]

# ------------------------------------------------------ containment (exact)
lines = []
nzero = nstrict = 0
for j in range(17):
    for k, (px, py) in enumerate(V[j]):
        for nm, g in (("x>=0", px), ("y>=0", py), ("x<=L", red((L - px).as_expr())),
                      ("y<=L", red((L - py).as_expr()))):
            sg = sign_at_t0(g)
            assert sg >= 0, f"CONTAINMENT FAIL sq{j} v{k} {nm}"
            if sg == 0:
                nzero += 1
            else:
                nstrict += 1
    print(f"  containment sq{j} ok", flush=True)
print(f"containment: {nstrict} strict, {nzero} exact zeros (wall contacts)", flush=True)

# ------------------------------------------------------ separation (exact)
pairs = []
ncontact = 0
for i in range(17):
    for j in range(i + 1, 17):
        found = None
        for owner, other in ((i, j), (j, i)):
            X, Y, C, S = SQ[owner]
            for aname, (nx, ny) in (("u+", (C, S)), ("v+", (-S, C)),
                                    ("u-", (-C, -S)), ("v-", (S, -C))):
                gs = []
                ok = True
                for (px, py) in V[other]:
                    g = red((nx * (px - X) + ny * (py - Y) - sp.Rational(1, 2)).as_expr())
                    sg = sign_at_t0(g)
                    gs.append(sg)
                    if sg < 0:
                        ok = False
                        break
                if ok:
                    found = (owner, aname, gs)
                    break
            if found:
                break
        assert found, f"SEPARATION FAIL pair ({i},{j})"
        pairs.append((i, j, found[0], found[1], found[2]))
        if min(found[2]) == 0:
            ncontact += 1
    print(f"  separation row {i} ok", flush=True)
print(f"separation: all 136 pairs certified; {ncontact} pairs in contact", flush=True)

with open('exact_certificate.txt', 'w') as f:
    f.write("EXACT CERTIFICATE (number field K = Q[t]/(P_t), t0 the unique root of P_t in [3/8,1/2])\n")
    f.write(f"isolating interval finally refined to [{_RS.a}, {_RS.b}] after {_RS.refinements} bisections\n")
    f.write(f"containment: {nstrict} strict, {nzero} exact zeros\n")
    f.write(f"separation: 136 pairs, {ncontact} with a contact\n\n")
    for (i, j, owner, aname, gs) in pairs:
        f.write(f"pair({i:2d},{j:2d}) separated by edge-line ({aname}) of sq{owner}; vertex signs {gs}\n")
print("wrote exact_certificate.txt")
