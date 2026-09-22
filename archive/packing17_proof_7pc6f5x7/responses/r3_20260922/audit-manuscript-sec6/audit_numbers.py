#!/usr/bin/env python3
"""Independent exact-rational replay of every number printed in Section 6 of SOLUTION.tex.

No project scripts are imported.  All decisions use fractions.Fraction; decimals printed
are 'for the eye' only (Decimal at 40 digits from exact rationals).
Enclosure strategy:
  pi        : Machin 16 atan(1/5) - 4 atan(1/239), alternating series -> [pi_lo, pi_hi]
  cos, sin  : alternating Taylor partial sums on [0, pi/4]  -> rational lower/upper bounds
  sqrt      : rational bisection to 10^-30
  arcsin    : bisection on sin with rational enclosures
"""
from fractions import Fraction as F
from decimal import Decimal, getcontext
getcontext().prec = 40

def dec(x, n=20):
    d = Decimal(x.numerator) / Decimal(x.denominator)
    return f"{d:.{n}f}"

# ---------- pi enclosure (Machin) ----------
def atan_bounds(x, terms):
    """alternating series atan(x)=x-x^3/3+...; for 0<x<1 partial sums alternate around the value"""
    s = F(0); lo = None; hi = None
    p = x
    for k in range(terms):
        term = p / (2 * k + 1)
        if k % 2 == 0:
            s += term; hi = s
        else:
            s -= term; lo = s
        p *= x * x
    return lo, hi

alo5, ahi5 = atan_bounds(F(1, 5), 40)
alo239, ahi239 = atan_bounds(F(1, 239), 20)
PI_LO = 16 * alo5 - 4 * ahi239
PI_HI = 16 * ahi5 - 4 * alo239
assert PI_LO < PI_HI and PI_HI - PI_LO < F(1, 10**40)
print("pi in [", dec(PI_LO, 30), ",", dec(PI_HI, 30), "]")

# ---------- sqrt enclosure ----------
def sqrt_bounds(q, eps=F(1, 10**30)):
    lo = F(0); hi = q if q >= 1 else F(1)
    while hi - lo > eps:
        m = (lo + hi) / 2
        if m * m <= q: lo = m
        else: hi = m
    return lo, hi

S2_LO, S2_HI = sqrt_bounds(F(2))

# ---------- cos / sin enclosures on [0, pi/4] ----------
def cos_bounds(x, terms=30):
    """x rational >= 0, x < 1.  Alternating series 1 - x^2/2 + x^4/24 - ...  partial sums with
    even number of terms are lower bounds, odd upper (terms decreasing for x<1)."""
    s = F(0); p = F(1); lo = hi = None
    for k in range(terms):
        term = p
        if k % 2 == 0: s += term; hi = s
        else: s -= term; lo = s
        p = p * x * x / ((2 * k + 1) * (2 * k + 2))
    return lo, hi

def sin_bounds(x, terms=30):
    s = F(0); p = x; lo = hi = None
    for k in range(terms):
        term = p
        if k % 2 == 0: s += term; hi = s
        else: s -= term; lo = s
        p = p * x * x / ((2 * k + 2) * (2 * k + 3))
    return lo, hi

def w_bounds_from_angle_bounds(t_lo, t_hi):
    """w(t)=cos t+sin t, t in [t_lo,t_hi] subset [0,pi/4]; w increasing so w(t_lo) <= w <= w(t_hi)."""
    clo, _ = cos_bounds(t_lo); slo, _ = sin_bounds(t_lo)
    _, chi = cos_bounds(t_hi); _, shi = sin_bounds(t_hi)
    # w(t_lo) >= cos_lo(t_lo)+sin_lo(t_lo); w(t_hi) <= cos_hi(t_hi)+sin_hi(t_hi)
    return clo + slo, chi + shi

def deg_bounds(deg):
    """enclosure of deg degrees in radians"""
    return F(deg) * PI_LO / 180, F(deg) * PI_HI / 180

L0 = F(11689, 2500)
print("\n=== Corollary 7.45 degrees ===")
tlo, thi = deg_bounds(F(149, 20))
wlo, whi = w_bounds_from_angle_bounds(tlo, thi)
bound_lo = 2 + 3 / whi
bound_hi = 2 + 3 / wlo
print("w(7.45deg) in [", dec(wlo, 15), ",", dec(whi, 15), "]")
print("2+3/w(7.45deg) in [", dec(bound_lo, 12), ",", dec(bound_hi, 12), "]")
print("claim 2+3/w >= 4.675658465 :", bound_lo >= F("4.675658465"))
print("margin over L0 (lower bound - L0) =", dec(bound_lo - L0, 12), " claim 5.8e-5:", (bound_lo - L0) >= F("5.8e-5"))
tlo, thi = deg_bounds(F(746, 100))
wlo, whi = w_bounds_from_angle_bounds(tlo, thi)
print("2+3/w(7.46deg) in [", dec(2 + 3 / whi, 12), ",", dec(2 + 3 / wlo, 12), "]  provably < L0:", (2 + 3 / wlo) < L0)

print("\n=== Corollary count-restricted instance (delta=1/64, m=2, beta=11.7deg) ===")
tlo, thi = deg_bounds(F(117, 10))
wlo_b, whi_b = w_bounds_from_angle_bounds(tlo, thi)
wlo_d, whi_d = w_bounds_from_angle_bounds(F(1, 64), F(1, 64))
val_lo = 2 + 2 / whi_b + 1 / whi_d
print("2+2/w(11.7)+1/w(1/64) >= ", dec(val_lo, 12), " claim >= 4.676767:", val_lo >= F("4.676767"), " > L0:", val_lo > L0)

print("\n=== all-tilted band [6deg, 7.7deg] ===")
tlo6, thi6 = deg_bounds(F(6)); tlo77, thi77 = deg_bounds(F(77, 10))
wlo6, whi6 = w_bounds_from_angle_bounds(tlo6, thi6)
wlo77, whi77 = w_bounds_from_angle_bounds(tlo77, thi77)
# w + 1/w increasing in w >= 1: lower bound uses wlo6 ; 3/w(7.7) lower bound uses whi77
val_lo = wlo6 + 1 / wlo6 + 3 / whi77
print("w(6)+1/w(6)+3/w(7.7) >= ", dec(val_lo, 12), " claim >= 4.675666:", val_lo >= F("4.675666"), " > L0:", val_lo > L0)

print("\n=== Corollary 1/64 ===")
x = F(1, 64)
ell_lb = 1 - x - x * x / 2 - x ** 3 / 6
print("1-x-x^2/2-x^3/6 =", ell_lb, " claim 1548095/1572864:", ell_lb == F(1548095, 1572864))
s = F(3937, 4000)
print("ell_lb - s =", ell_lb - s, " claim 451/196608000:", ell_lb - s == F(451, 196608000), " positive:", ell_lb > s)
# check the Taylor bounds themselves are valid lower bounds via the rigorous enclosure
clo, chi = cos_bounds(x); slo, shi = sin_bounds(x); s2lo, s2hi = sin_bounds(2 * x)
ell_lo = clo + slo - s2hi; ell_hi = chi + shi - s2lo
print("rigorous ell(1/64) in [", dec(ell_lo, 20), ",", dec(ell_hi, 20), "]  contains claim bound:", ell_lo >= ell_lb)
print("L0/5 =", L0 / 5, " claim 11689/12500:", L0 / 5 == F(11689, 12500), " < s:", L0 / 5 < s)
print("7071^2 =", 7071 ** 2, " claim 49999041:", 7071 ** 2 == 49999041, " < 2*5000^2:", 7071 ** 2 < 2 * 5000 ** 2)
# (2L0-4-sqrt2)/4 < s  <=>  sqrt2 > 2L0-4-4s
rhs = 2 * L0 - 4 - 4 * s
print("2L0-4-4s =", rhs, " (=7071/5000?)", rhs == F(7071, 5000))
h2 = (2 * L0 - 4 - S2_HI) / 4, (2 * L0 - 4 - S2_LO) / 4
print("(2L0-4-sqrt2)/4 in [", dec(h2[0], 12), ",", dec(h2[1], 12), "]  claim 0.98424661:", h2[0] > F("0.98424660") and h2[1] < F("0.98424662"))
print("9/2 < L0 < 4+1/sqrt2 :", F(9, 2) < L0, L0 < 4 + 1 / S2_LO)

print("\n=== ceiling of the two-tilts mechanism: delta with ell(delta) = (2L0-4-sqrt2)/4 ===")
# ell = 1 + w - w^2 = c  ->  w = (1 + sqrt(1+4(1-c)))/2 ; delta = arcsin(w/sqrt2) - pi/4
c_lo, c_hi = h2
def w_from_ell(c):
    lo, hi = sqrt_bounds(1 + 4 * (1 - c))
    return (1 + lo) / 2, (1 + hi) / 2
w_lo = w_from_ell(c_hi)[0]; w_hi = w_from_ell(c_lo)[1]   # ell decreasing in w
print("w threshold in [", dec(w_lo, 15), ",", dec(w_hi, 15), "]")
def arcsin_bounds(y_lo, y_hi, iters=110):
    """returns [t_lo,t_hi] with sin(t_lo) <= y_lo, sin(t_hi) >= y_hi, t in [0, pi/2]. bisection with enclosures"""
    def sin_lo(t): return sin_bounds(t)[0]
    def sin_hi(t): return sin_bounds(t)[1]
    lo, hi = F(0), PI_HI / 2
    for _ in range(iters):
        m = (lo + hi) / 2
        if sin_hi(m) <= y_lo: lo = m
        else: hi = m
    t_lo = lo
    lo, hi = F(0), PI_HI / 2
    for _ in range(iters):
        m = (lo + hi) / 2
        if sin_lo(m) >= y_hi: hi = m
        else: lo = m
    t_hi = hi
    return t_lo, t_hi
# w = sqrt2 sin(t+pi/4): sin(t+pi/4) = w/sqrt2
y_lo = w_lo / S2_HI; y_hi = w_hi / S2_LO
a_lo, a_hi = arcsin_bounds(y_lo, y_hi)
d_lo = a_lo - PI_HI / 4; d_hi = a_hi - PI_LO / 4
deg_lo = d_lo * 180 / PI_HI; deg_hi = d_hi * 180 / PI_LO
print("delta ceiling in degrees [", dec(deg_lo, 10), ",", dec(deg_hi, 10), "]  claim 0.8958548:", deg_lo > F("0.8958547") and deg_hi < F("0.8958549"))
print("1/64 rad in degrees [", dec(F(1, 64) * 180 / PI_HI, 10), ",", dec(F(1, 64) * 180 / PI_LO, 10), "]  (claim 0.89525 / 0.8952465)")
print("1/64 rad below ceiling:", F(1, 64) * 180 / PI_LO < deg_lo, " relative gap:", dec((deg_lo - F(1,64)*180/PI_LO) / deg_lo, 8))

print("\n=== fifteen-core constants ===")
d = L0 - 4 * s; gamma = L0 - 4; D = s + d
print("d =", d, "==3693/5000:", d == F(3693, 5000), " gamma =", gamma, "==1689/2500:", gamma == F(1689, 2500), " D =", D, "==34457/20000:", D == F(34457, 20000))
print("4s<L0<5s:", 4 * s < L0 < 5 * s, " (gamma+d)^2 =", (gamma + d) ** 2, "<2:", (gamma + d) ** 2 < 2, " 2gamma>1:", 2 * gamma > 1)
print("sqrt2 - gamma - d >= ", dec(S2_LO - gamma - d, 12), "(positive:", S2_LO - gamma - d > 0, ")")

print("\n=== Corollary 13.826 ===")
W = F(121, 100)
f0 = W - gamma * (W * W - 1)
print("f0 =", f0, "==22411351/25000000:", f0 == F(22411351, 25000000))
print("2f0-D =", 2 * f0 - D, "==437863/6250000:", 2 * f0 - D == F(437863, 6250000), " >0:", 2 * f0 - D > 0)
print("1/W-(D-f0) =", 1 / W - (D - f0), "==152221/3025000000:", 1 / W - (D - f0) == F(152221, 3025000000), " >0:", 1 / W - (D - f0) > 0, " ~", dec(1 / W - (D - f0), 10))
# tilt threshold arcsin(W/sqrt2)-pi/4 in degrees
y_lo = W / S2_HI; y_hi = W / S2_LO
a_lo, a_hi = arcsin_bounds(y_lo, y_hi)
d_lo = a_lo - PI_HI / 4; d_hi = a_hi - PI_LO / 4
deg_lo = d_lo * 180 / PI_HI; deg_hi = d_hi * 180 / PI_LO
print("tilt threshold in degrees [", dec(deg_lo, 12), ",", dec(deg_hi, 12), "]")
print("  > 13.8259 :", deg_lo > F("13.8259"), "   > 13.826 :", deg_lo > F("13.826"), "  (13.826 claimed in closing subsection / intro)")
print("  printed 13.8259955 consistent:", deg_lo > F("13.8259955") and deg_hi < F("13.8259956"))
# largest W for which the second alternative is still excluded: g(W) = f(W) + 1/W - D = 0
def g(Wv): return Wv - gamma * (Wv * Wv - 1) + 1 / Wv - D
lo, hi = F(121, 100), F(122, 100)
assert g(lo) > 0 and g(hi) < 0
for _ in range(80):
    m = (lo + hi) / 2
    if g(m) > 0: lo = m
    else: hi = m
print("W_max in [", dec(lo, 12), ",", dec(hi, 12), "]  W_max - 1.21 ~", dec(lo - W, 10), " claim 'within 4e-5':", hi - W < F("4e-5"))
# axis-parallel remaining square: inf f(w)+1/w = 3/sqrt2 - gamma vs 2D-2
inf_lo = 3 / S2_HI - gamma
print("3/sqrt2-gamma >= ", dec(inf_lo, 12), " 2D-2 =", 2 * D - 2, " excess >= ", dec(inf_lo - (2 * D - 2), 10), " claim >2e-5:", inf_lo - (2 * D - 2) > F("2e-5"))
# check monotonicity claim: derivative 1-2 gamma w - 1/w^2 < 0 on [1, sqrt2]; its max is at w^3 = 1/gamma
# g'(w) = 1 - 2 gamma w - 1/w^2 ; g''(w) = -2 gamma + 2/w^3 ; check g' at w*=(1/gamma)^(1/3) via sampling upper bound:
# g'(w) <= 1 - 2 gamma w - 1/w^2 evaluated at the maximiser; bound: for all w in [1,sqrt2], 2 gamma w >= 2 gamma and 1/w^2 >= 1/2 -> g' <= 1 - 2gamma - 1/2 = 0.5 - 1.3512 < 0
print("crude bound: 1 - 2gamma - 1/2 =", 1 - 2 * gamma - F(1, 2), " <0:", 1 - 2 * gamma - F(1, 2) < 0, " so f(w)+1/w strictly decreasing on [1,sqrt2] (PROVED)")

print("\n=== f_j > d for every tilt: min(1, sqrt2-gamma) - d ===")
print("sqrt2 - gamma > d:", S2_LO - gamma > d, " margin >=", dec(S2_LO - gamma - d, 10))

print("\n=== 5.3116 / 0.0927051 (Cor tiltforced, cited context only) ===")
LB_lo, LB_hi = F("4.6755300936045509"), F("4.67553009360455096")
# delta* = arcsin(2sqrt2/(LB-1)) - pi/4
y_lo = 2 * S2_LO / (LB_hi - 1); y_hi = 2 * S2_HI / (LB_lo - 1)
a_lo, a_hi = arcsin_bounds(y_lo, y_hi)
print("delta* rad in [", dec(a_lo - PI_HI / 4, 9), ",", dec(a_hi - PI_LO / 4, 9), "] deg [", dec((a_lo - PI_HI / 4) * 180 / PI_HI, 6), ",", dec((a_hi - PI_LO / 4) * 180 / PI_LO, 6), "]")
print("\nALL DONE (every item above printed; nothing skipped)")
