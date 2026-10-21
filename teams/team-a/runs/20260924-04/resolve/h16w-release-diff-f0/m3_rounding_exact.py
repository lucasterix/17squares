#!/usr/bin/env python3
"""Exact resolution checker: rounding of Corollary M3 (TEAM-B-R02-H16W, release cfe8ee4).

Own code (resolver h16w-release-diff-f0). No producer code imported. Standard library only.
All certified comparisons use fractions.Fraction / exact integers. Never run with python -O
(checks do not use assert; they call check(), which exits non-zero on failure).

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/resolve/h16w-release-diff-f0/m3_rounding_exact.py
Expected last line: M3 ROUNDING RESOLUTION PASS

Notation: unsigned tilt tau in [0, pi/4]; width w(tau) = cos tau + sin tau = |cos th|+|sin th|.
t(W) := the unique tau in [0, pi/4] with w(tau) = W, for 1 <= W <= sqrt2;
t(W) = arcsin(W/sqrt2) - pi/4 = 2 atan(m*(W)), m = tan(tau/2),
w(m) = (1 + 2m - m^2)/(1 + m^2) on m in [0, sqrt2 - 1].
"""
from fractions import Fraction as F
from math import isqrt
import json
import sys

N_FAIL = 0


def check(cond, msg):
    global N_FAIL
    if cond:
        print("ok   " + msg)
    else:
        N_FAIL += 1
        print("FAIL " + msg)


def dec(q, d=12):
    """Decimal string of a Fraction truncated toward -inf (display only)."""
    s = -1 if q < 0 else 1
    q = abs(q)
    ip = q.numerator // q.denominator
    fp = q - ip
    digs = (fp * 10 ** d).numerator // (fp * 10 ** d).denominator
    return ("-" if s < 0 else "") + str(ip) + "." + str(digs).rjust(d, "0")


W = F(21, 20)

# ---------------------------------------------------------------- Part 0: pi bracket (Machin)
# (5+i)^4 (239-i) = 114244 (1+i) as Gaussian integers, so
# 4 atan(1/5) - atan(1/239) == pi/4 (mod 2pi); the left side lies in (-1/239, 4/5), whose only
# representative of pi/4 + 2 pi Z is pi/4 (pi > 3). Hence pi = 16 atan(1/5) - 4 atan(1/239).
def gmul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


z = (1, 0)
for _ in range(4):
    z = gmul(z, (5, 1))
z = gmul(z, (239, -1))
check(z == (114244, 114244), "Gaussian identity (5+i)^4 (239-i) = 114244 (1+i)")


def atan_bounds(x, n):
    """0 < x <= 1 rational. Alternating series with strictly decreasing term magnitudes
    x^(2k+1)/(2k+1): S_(2n+1) < atan x < S_(2n). Returns (lo, hi)."""
    assert_ok = (0 < x <= 1)
    if not assert_ok:
        raise SystemExit("atan_bounds domain")
    s = F(0)
    part = []
    for k in range(2 * n + 2):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        part.append(s)
    return part[2 * n + 1], part[2 * n]


a5 = atan_bounds(F(1, 5), 20)
a239 = atan_bounds(F(1, 239), 6)
PI_LO = 16 * a5[0] - 4 * a239[1]
PI_HI = 16 * a5[1] - 4 * a239[0]
check(PI_LO < PI_HI and PI_HI - PI_LO < F(1, 10 ** 25), "pi bracket width < 1e-25")
check(F(314159265358979, 10 ** 14) < PI_LO and PI_HI < F(314159265358980, 10 ** 14),
      "3.14159265358979 < pi_lo < pi_hi < 3.14159265358980")
print("     pi in [%s, %s]" % (dec(PI_LO, 20), dec(PI_HI, 20)))


def deg_to_rad_lo(c):  # rational lower bound of c degrees in radians (c > 0)
    return c * PI_LO / 180


def deg_to_rad_hi(c):
    return c * PI_HI / 180


# ---------------------------------------------------------------- Part A: algebraic route
# w(m) = W  <=>  20(1+2m-m^2) - 21(1+m^2) = 0  <=>  41 m^2 - 40 m + 1 = 0.
for m in (F(0), F(1), F(2), F(7, 3)):
    lhs = 20 * (1 + 2 * m - m * m) - 21 * (1 + m * m)
    check(lhs == -(41 * m * m - 40 * m + 1), "identity 20(1+2m-m^2)-21(1+m^2) = -(41m^2-40m+1) at m=%s" % m)
# (a degree-2 polynomial identity checked at >= 3 points holds identically)
NN = 10 ** 30
a = isqrt(359 * NN * NN)
check(a * a < 359 * NN * NN < (a + 1) * (a + 1), "sqrt359 in (a/N, (a+1)/N), N = 10^30")
M_LO = (20 - F(a + 1, NN)) / 41   # m* = (20 - sqrt359)/41 is in (M_LO, M_HI)
M_HI = (20 - F(a, NN)) / 41
check(M_LO > 0, "m* > 0")
check((M_HI + 1) ** 2 < 2, "m* < sqrt2 - 1 (so m* is the tilt root in [0, pi/4])")
check((F(20, 41) + 1) ** 2 > 2, "other root (20+sqrt359)/41 > 20/41 > sqrt2 - 1 (not a tilt in [0, pi/4])")


def w_of_m(m):
    return (1 + 2 * m - m * m) / (1 + m * m)


# w'(m) = -2(m^2+2m-1)/(1+m^2)^2 > 0 on [0, sqrt2-1): w increasing there.
for m in (F(0), F(1, 10), F(2, 5)):
    num = (2 - 2 * m) * (1 + m * m) - (1 + 2 * m - m * m) * (2 * m)
    check(num == -2 * (m * m + 2 * m - 1), "derivative numerator identity at m=%s" % m)
check(w_of_m(M_LO) < W < w_of_m(M_HI), "w(M_LO) < 21/20 < w(M_HI) (consistency)")

# t = 2 atan(m*), atan increasing:
lo_lo, _ = atan_bounds(M_LO, 6)
_, hi_hi = atan_bounds(M_HI, 6)
T_RAD_LO = 2 * lo_lo
T_RAD_HI = 2 * hi_hi
T_DEG_LO = T_RAD_LO * 180 / PI_HI
T_DEG_HI = T_RAD_HI * 180 / PI_LO
print("     [A] t(21/20) in (%s, %s) rad" % (dec(T_RAD_LO, 14), dec(T_RAD_HI + F(1, 10 ** 14), 14)))
print("     [A] t(21/20) in (%s, %s) deg" % (dec(T_DEG_LO, 12), dec(T_DEG_HI + F(1, 10 ** 12), 12)))
check(T_DEG_HI - T_DEG_LO < F(1, 10 ** 15), "[A] degree bracket width < 1e-15")
check(T_DEG_HI < F(29416, 10000), "[A] t(21/20) < 2.9416 deg  (so 'tau_3 > 2.9416 deg' does NOT follow)")
check(T_DEG_LO > F(29415, 10000), "[A] t(21/20) > 2.9415 deg  (repair lower bound, degrees)")
check(T_DEG_LO > F(294157, 100000), "[A] t(21/20) > 2.94157 deg (sharper safe repair)")
check(T_DEG_HI < F(294158, 100000), "[A] t(21/20) < 2.94158 deg ('~ 2.94157 deg' is correct to 5 decimals, truncated)")
check(T_RAD_LO > F(5134, 100000), "[A] t(21/20) > 0.05134 rad (repair lower bound, radians)")
check(T_RAD_HI < F(51341, 1000000), "[A] t(21/20) < 0.051341 rad ('~ 0.051340 rad' is a correct truncation)")

# ---------------------------------------------------------------- Part B: trig route (independent of A)
# For 0 < x < 1: x - x^3/6 < sin x < x - x^3/6 + x^5/120, 1 - x^2/2 < cos x < 1 - x^2/2 + x^4/24
# (alternating series, strictly decreasing terms). w(x) = cos x + sin x is strictly increasing
# on [0, pi/4] (w' = cos x - sin x > 0 on [0, pi/4)), w(0) = 1 < 21/20 < sqrt2 = w(pi/4).
def w_lo(x):
    return (x - x ** 3 / 6) + (1 - x ** 2 / 2)


def w_hi(x):
    return (x - x ** 3 / 6 + x ** 5 / 120) + (1 - x ** 2 / 2 + x ** 4 / 24)


def below_quarter_pi(x):
    return 0 < x < PI_LO / 4


# (B1) x0 := 2.9416 * pi_lo/180 <= 2.9416 deg. w(x0) > w_lo(x0) > 21/20 = w(t) => t < x0 <= 2.9416 deg.
x0 = deg_to_rad_lo(F(29416, 10000))
check(below_quarter_pi(x0) and w_lo(x0) > W,
      "[B] w(2.9416 deg) > 21/20 (so t(21/20) < 2.9416 deg; 'tau_3 > 2.9416 deg' is not implied)")
print("     [B] w_lo(2.9416 deg) - 21/20 >= %s" % dec(w_lo(x0) - W, 12))
# (B2) x1 := 2.9415 * pi_hi/180 >= 2.9415 deg. w(x1) < w_hi(x1) < 21/20 => t > x1 >= 2.9415 deg.
x1 = deg_to_rad_hi(F(29415, 10000))
check(below_quarter_pi(x1) and w_hi(x1) < W, "[B] w(2.9415 deg) < 21/20 (so t(21/20) > 2.9415 deg)")
x1b = deg_to_rad_hi(F(294157, 100000))
check(below_quarter_pi(x1b) and w_hi(x1b) < W, "[B] w(2.94157 deg) < 21/20 (so t(21/20) > 2.94157 deg)")
# (B3) radians
check(w_hi(F(5134, 100000)) < W, "[B] w(0.05134) < 21/20 (so t(21/20) > 0.05134 rad)")
check(w_lo(F(51341, 1000000)) > W, "[B] w(0.051341) > 21/20 (so t(21/20) < 0.051341 rad)")

# ---------------------------------------------------------------- Part C: the rest of the l.104 sentence and r3
# tau_2 > 5.79 deg is H16-R3 (accepted) with tau_2 > t(5479/5000): the rounding needs t(5479/5000) > 5.79 deg.
x2 = deg_to_rad_hi(F(579, 100))
check(below_quarter_pi(x2) and w_hi(x2) < F(5479, 5000), "[C] t(5479/5000) > 5.79 deg (the tau_2 rounding in l.104 is safe)")
# Half-angle threshold r3 used in H16W_results.tex part (i): w(r3) < 21/20 <= w(r3 + 2^-32).
r3 = F(110276394, 2 ** 32)
r3p = r3 + F(1, 2 ** 32)
check((r3p + 1) ** 2 < 2, "[C] r3 + 2^-32 < sqrt2 - 1 (monotone range of w(m))")
check(w_of_m(r3) < W <= w_of_m(r3p), "[C] w(r3) < 21/20 <= w(r3 + 2^-32): removing {m <= r3} is safe")
check(r3 < M_HI and M_LO < r3p, "[C] m* in (r3, r3 + 2^-32] consistent with the sqrt bracket")
check(1 + F(1, 64) < W, "[C] cos(1/64)+sin(1/64) <= 1 + 1/64 < 21/20 (M3 contains F15)")

# ---------------------------------------------------------------- Part D: negative control E1 (actual packing, U < V)
# 60-digit decimals read as exact rationals; decimal error of |cos|+|sin| is < 1e-50 (margin used).
with open("archive/legacy_workspace/candidate_data.json") as fh:
    E1 = json.load(fh)
widths = [abs(F(s["cos"])) + abs(F(s["sin"])) for s in E1["squares"]]
check(len(widths) == 17, "E1 has 17 squares")
eps = F(1, 10 ** 50)
W2 = w_hi(deg_to_rad_hi(F(29416, 10000)))   # >= w(2.9416 deg)
n_wide = sum(1 for x in widths if x - eps > W)
n_wide2 = sum(1 for x in widths if x - eps > W2)
print("     E1: #width > 21/20: %d; #width > w(2.9416 deg): %d" % (n_wide, n_wide2))
check(n_wide >= 3, "E1 satisfies M3 (>= 3 widths > 21/20): M3 does not exclude E1")
check(n_wide2 >= 3, "E1 also has tau_3 > 2.9416 deg: E1 does not refute the unsafe form either (unproved, not disproved)")

if N_FAIL:
    print("M3 ROUNDING RESOLUTION FAIL (%d)" % N_FAIL)
    sys.exit(1)
print("M3 ROUNDING RESOLUTION PASS")
