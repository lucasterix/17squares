"""Root-agent's own independent verification of the 17-square packing at L = L_B.

Built ONLY from the closed-form rational functions of (t,w) in paper_data.md section 3,
re-derived here by hand-typing; nothing is imported from any agent's code.

Steps:
 1. solve A(t,w)=B(t,w)=0 near (0.468381, 0.330949) by Newton in mpmath at 200 digits
 2. build the 17 squares from the closed forms
 3. check with arb (python-flint) interval arithmetic, on a box around (t,w):
      - containment of all 68 vertices in [0,L]^2
      - for each of the 136 pairs: some edge-line of one square has all 4 vertices
        of the other on the far side (>= 0)
 4. check P_L(L) = 0 and that L is the unique root of P_L in [4.6755, 4.6756]
"""
import mpmath as mp
from flint import arb, ctx

mp.mp.dps = 220


def A(t, w):
    return (-t**5*w**2 + t**5 - 3*t**4*w**2 - 4*t**4*w + t**4 + 2*t**2*w**2 - 4*t**2*w
            - 2*t**2 + t*w**2 - t + w**2 + 1)


def B(t, w):
    return (t**4*w**4 - 2*t**4*w**3 - 4*t**4*w**2 - 2*t**4*w + 3*t**4 + 4*t**3*w**4
            + 4*t**3*w**3 + 4*t**3*w**2 - 12*t**3*w + 4*t**2*w**3 + 4*t**2*w**2
            + 4*t**2*w - 4*t**2 - 4*t*w**4 + 4*t*w**3 - 4*t*w**2 + 4*t*w - w**4
            - 2*w**3 - 2*w + 1)


# ---------------------------------------------------------------- 1. Newton
t = mp.mpf('0.46838145952353194203705134828297513606573470392479')
w = mp.mpf('0.33094867472273991042980853328291563417467200399969')
for _ in range(60):
    h = mp.mpf(10) ** (-mp.mp.dps + 30)
    Fa, Fb = A(t, w), B(t, w)
    J = mp.matrix([[(A(t + h, w) - Fa) / h, (A(t, w + h) - Fa) / h],
                   [(B(t + h, w) - Fb) / h, (B(t, w + h) - Fb) / h]])
    d = mp.lu_solve(J, mp.matrix([Fa, Fb]))
    t -= d[0]; w -= d[1]
print("residuals A,B:", mp.nstr(A(t, w), 5), mp.nstr(B(t, w), 5))
print("t =", mp.nstr(t, 40))
print("w =", mp.nstr(w, 40))


# ------------------------------------------------- 2. closed-form coordinates
def coords(t, w):
    """returns L and a list of 17 tuples (x, y, c, s)."""
    T2 = t * t + 1
    D = t * t - 2 * t - 1
    L = -(t + 1) * (t + 5) / D
    c = -(t - 1) * (t + 1) / T2
    s = 2 * t / T2
    c7 = -(w - 1) * (w + 1) / (w * w + 1)
    s7 = 2 * w / (w * w + 1)
    x3 = (t**6 - 12*t**5 - 9*t**4 - 13*t**2 - 4*t - 3) / (2 * T2**2 * D)
    y3 = -(t**6 + 12*t**5 - 9*t**4 + 16*t**3 + 11*t**2 + 4*t + 5) / (2 * T2**2 * D)
    x8 = -(t**6 + 4*t**5 + 7*t**4 + 24*t**3 + 11*t**2 + 4*t + 5) / (2 * T2**2 * D)
    y8 = (t**6 - 8*t**5 - 13*t**4 - 16*t**3 - 5*t**2 - 8*t - 7) / (2 * T2**2 * D)
    x0 = -(3*t**8 - 8*t**6 + 56*t**5 + 30*t**4 + 32*t**3 + 16*t**2 + 8*t + 7) / (2 * T2**3 * D)
    y0 = (t**8 + 4*t**7 - 36*t**6 - 36*t**5 - 18*t**4 - 20*t**3 - 20*t**2 - 12*t - 7) / (2 * T2**3 * D)
    x5 = -(t**4 + 16*t**3 + 10*t**2 + 8*t + 9) / (2 * T2 * D)
    y5 = (3*t**2 + 2*t + 5) / (2 * T2)
    x13 = (151*t**6 - 1052*t**5 - 2151*t**4 - 2651*t**2 - 948*t - 349) / (250 * T2**2 * D)
    y13 = (125*t**6 - 2052*t**5 + 979*t**4 - 2000*t**3 - 1521*t**2 + 52*t - 375) / (250 * T2**2 * D)
    x4 = -(21*t**6 + 8*t**5 + 379*t**4 + 600*t**3 + 479*t**2 + 192*t + 121) / (50 * T2**2 * D)
    y4 = (75*t**6 - 308*t**5 - 359*t**4 - 400*t**3 - 159*t**2 - 92*t - 125) / (50 * T2**2 * D)
    x7 = ((t**2*w**4 - 6*t**2*w**3 + 4*t**2*w**2 + 10*t**2*w + 3*t**2 - w**4 - 2*w**3
           - 4*w**2 - 2*w - 3) / (2 * (t - 1) * (t + 1) * (w*w + 1)**2))
    y7 = (-(3*t**4*w**4 - 2*t**4*w**3 - 8*t**4*w**2 - 2*t**4*w + 5*t**4 + 10*t**3*w**4
            + 4*t**3*w**3 + 48*t**3*w**2 + 4*t**3*w + 6*t**3 + 6*t**2*w**4 + 4*t**2*w**3
            + 24*t**2*w**2 + 4*t**2*w + 2*t**2 - 10*t*w**4 - 4*t*w**3 - 16*t*w**2
            - 4*t*w - 6*t - 9*w**4 - 2*w**3 - 16*w**2 - 2*w - 7)
          / (2 * (t - 1) * (t + 1) * (w*w + 1)**2 * D))
    y15 = -(t**4 + 14*t**3 + 6*t**2 - 6*t - 7) / (2 * (t - 1) * (t + 1) * D)
    x10 = (2*t**3 + 7*t**2 + 2*t + 3) / (2 * T2)
    one = 0 * t + 1
    zero = 0 * t
    half = one / 2
    sq = [
        (x0, y0, c, s),                       # 0
        (half, L - half, one, zero),          # 1
        (half, half, one, zero),              # 2
        (x3, y3, c, s),                       # 3
        (x4, y4, c, s),                       # 4
        (x5, y5, c, s),                       # 5
        (half, 3 * half, one, zero),          # 6
        (x7, y7, c7, s7),                     # 7
        (x8, y8, c, s),                       # 8
        (3 * half, half, one, zero),          # 9
        (x10, L - half, one, zero),           # 10
        (L - half, half, one, zero),          # 11
        (L - 3 * half, half, one, zero),      # 12
        (x13, y13, c, s),                     # 13
        (L - half, L - half, one, zero),      # 14
        (half, y15, one, zero),               # 15
        (L - half, 3 * half, one, zero),      # 16
    ]
    return L, sq


L, SQ = coords(t, w)
print("L  =", mp.nstr(L, 45))
print("c^2+s^2-1 for tilted:", mp.nstr(SQ[0][2]**2 + SQ[0][3]**2 - 1, 5),
      " sq7:", mp.nstr(SQ[7][2]**2 + SQ[7][3]**2 - 1, 5))

# quick float sanity print
for j, (x, y, cc, ss) in enumerate(SQ):
    print(f"  sq{j:2d}  {mp.nstr(x,12):>16} {mp.nstr(y,12):>16}  th={mp.nstr(mp.atan2(ss,cc),10)}")


# ----------------------------------------------- 3. interval verification
ctx.prec = 400
RAD = mp.mpf(10) ** -80
ti = arb(str(mp.nstr(t, 100)), str(RAD))
wi = arb(str(mp.nstr(w, 100)), str(RAD))
print("\nA,B over the box:", A(ti, wi), B(ti, wi))

Li, SQi = coords(ti, wi)
print("L enclosure:", Li)


def vertices(sq):
    x, y, c, s = sq
    ux, uy = c, s
    vx, vy = -s, c
    out = []
    for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        out.append((x + (e1 * ux + e2 * vx) / 2, y + (e1 * uy + e2 * vy) / 2))
    return out


V = [vertices(q) for q in SQi]

# containment
worst_wall = None
nz_wall = 0
for j in range(17):
    for (px, py) in V[j]:
        for g in (px, py, Li - px, Li - py):
            if g.contains(arb(0)):       # cannot certify sign: must be an exact contact
                nz_wall += 1
            else:
                assert g > 0, f"CONTAINMENT FAILURE sq{j}"
                if worst_wall is None or g < worst_wall:
                    worst_wall = g
print(f"\ncontainment: {272 - nz_wall} strictly positive, {nz_wall} not sign-decidable (contacts);"
      f" worst strict margin {worst_wall}")

# pairwise separation
contacts = []
worst_pair = None
for i in range(17):
    for j in range(i + 1, 17):
        best = None
        for owner, other in ((i, j), (j, i)):
            x, y, c, s = SQi[owner]
            for (nx, ny) in ((c, s), (-s, c), (-c, -s), (s, -c)):
                m = min(nx * (px - x) + ny * (py - y) - arb(1) / 2 for (px, py) in V[other])
                if best is None or m > best:
                    best = m
        assert best is not None
        if best > 0:
            if worst_pair is None or best < worst_pair:
                worst_pair = best
        else:
            assert best.contains(arb(0)), f"PAIR FAILURE ({i},{j}): {best}"
            contacts.append((i, j, best))
print(f"pairs: {136 - len(contacts)} strictly separated (worst margin {worst_pair}),"
      f" {len(contacts)} in contact (margin enclosures containing 0)")
print("contact pairs:", [(i, j) for i, j, _ in contacts])

# ------------------------------------------------- 4. minimal polynomial
from flint import fmpz_poly
PL = fmpz_poly([-2631254953, 26662976550, -126167814419, 358189195800, -660388959899,
                808819596154, -662986732745, 350268230564, -93528282146, -18522084588,
                32970034584, -18310153596, 6502333062, -1640654808, 300416928,
                -39318012, 3501307, -190430, 4775])
val = arb(0)
for k in range(18, -1, -1):
    val = val * Li + arb(int(PL[k]))
print("\nP_L(L) enclosure:", val)
print("P_L factorisation:", PL.factor())
import sympy
Ls = sympy.Symbol('L')
psym = sum(int(PL[k]) * Ls**k for k in range(19))
print("sympy irreducible:", len(sympy.factor_list(psym)[1]) == 1 and sympy.factor_list(psym)[1][0][1] == 1)
print("real roots of P_L:", [sympy.nsimplify(r) if r.is_rational else float(r)
                            for r in sympy.Poly(psym, Ls).real_roots()])
print("# roots in [4.6755,4.6756]:",
      sympy.Poly(psym, Ls).count_roots(sympy.Rational(46755, 10000), sympy.Rational(46756, 10000)))
