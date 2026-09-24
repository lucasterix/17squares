"""xa_facts.py -- exact re-check (own code, Fractions only) of the numerical facts that the certificates of
T(27/2)-RC need ABOVE 12 deg, at theta = 27/2, 14 and 17 deg (every fact is monotone in the tilt on [0,45 deg],
so it is checked at the upper end theta with outward-rounded bounds).  Expected last line: XA_FACTS PASS.

Notation: V = 11689/2500, s = 3937/4000, d = V - 4s, h = s - d; w(t) = cos t + sin t; r(t) = (s w - 1)/2;
R(t) = r(t) w(t) (>= |e|_inf for e in F_t).  cos/sin bracketed by alternating Taylor partial sums; pi in
(3.14159, 3.1416); sqrt2 in (14142/10000, 14143/10000).
 F0  s w(9/10 deg) < 1                         (lower cut: every T tilt of an R-C packing is > 9/10 deg)
 F1  cos t - sin t > sqrt2 - 1/s               (hypothesis of FREE / SIDE; decreasing in t)
 F2  d cos t + s sin t < 1                     (PIN': a free square contains no two adjacent corners; increasing)
 F3  s - 2 sqrt2 r > sqrt2 h                   (PIN': only one translate of Phi_j meets cl(I^2))
 F4  2 (h + 2R)^2 < 1                          (two T squares on one gap cross overlap -> distinct sites)
 F5  h + R < s/2                               (p = kappa + e - zeta lies in [-s/2,s/2]^2: SIDE applies)
 F6  s > h + 2R  and  sqrt2 (h + R + r) < s    (reach: only the translate kappa + e + F_t meets I^2; inf-norm
                                                form used by xc_cert, Euclidean form used by p3fold_ck)
 F7  R < s/2                                   (sites along an axis lie in -1..3)
 F8  d + s/2 - R - w/2 > 0, 3s/2 + R + w/2 < d + 2s   (canonical square meets only canonical indices 0, 1)
 F9  g(w) = w(2 - s w) - s: sign at w(theta) (> 0 would force sites {0,1,2}; < 0 means sites -1..3 needed)
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500); s = Fr(3937, 4000); d = V - 4 * s; h = s - d
PI_LO, PI_HI = Fr(314159, 100000), Fr(31416, 10000)
SQ2_LO, SQ2_HI = Fr(14142, 10000), Fr(14143, 10000)
assert SQ2_LO ** 2 < 2 < SQ2_HI ** 2 and PI_LO < Fr(355, 113) < PI_HI


def sc(x, n=30):
    x = Fr(x); assert 0 <= x <= 1
    S = []; a = Fr(0); t = x
    for k in range(n):
        a += t if k % 2 == 0 else -t
        S.append(a); t = t * x * x / ((2 * k + 2) * (2 * k + 3))
    C = []; a = Fr(0); t = Fr(1)
    for k in range(n):
        a += t if k % 2 == 0 else -t
        C.append(a); t = t * x * x / ((2 * k + 1) * (2 * k + 2))
    return min(S[-2:]), max(S[-2:]), min(C[-2:]), max(C[-2:])


def deg_bounds(deg):
    """(sin_lo, sin_hi, cos_lo, cos_hi) valid for the angle deg degrees."""
    a = sc(Fr(deg) * PI_LO / 180); b = sc(Fr(deg) * PI_HI / 180)
    return a[0], b[1], b[2], a[3]          # sin increasing, cos decreasing on [0, pi/2]


ok = True
slo, shi, clo, chi = deg_bounds(Fr(9, 10))
f0 = s * (chi + shi) < 1
print('F0 s w(9/10 deg) <= %.6f < 1: %s' % (float(s * (chi + shi)), f0)); ok &= f0
for th in (Fr(27, 2), Fr(14), Fr(17)):
    slo, shi, clo, chi = deg_bounds(th)
    whi = chi + shi; wlo = clo + slo
    rhi = (s * whi - 1) / 2; Rhi = rhi * whi
    f1 = clo - shi > SQ2_HI - 1 / s
    f2 = d * chi + s * shi < 1
    f3 = s - 2 * SQ2_HI * rhi > SQ2_HI * h
    f4 = 2 * (h + 2 * Rhi) ** 2 < 1
    f5 = h + Rhi < s / 2
    f6 = s > h + 2 * Rhi and SQ2_HI * (h + Rhi + rhi) < s
    f7 = Rhi < s / 2
    f8 = d + s / 2 - Rhi - whi / 2 > 0 and 3 * s / 2 + Rhi + whi / 2 < d + 2 * s
    g = wlo * (2 - s * wlo) - s          # g is concave with g(1) > 0; here only its sign at w(theta) is reported
    res = [f1, f2, f3, f4, f5, f6, f7, f8]
    print('theta %s deg: w in [%.5f, %.5f], r <= %.5f, R <= %.5f; F1..F8 %s; g(w(theta)) ~ %.5f (%s)'
          % (th, float(wlo), float(whi), float(rhi), float(Rhi), res, float(g),
             'sites {0,1,2} would suffice' if g > 0 else 'sites -1..3 needed (container filter)'))
    ok &= all(res)
# F9 also at 12 and 12.4 deg (the switch point of the container corollary)
for th in (Fr(12), Fr(124, 10), Fr(125, 10)):
    slo, shi, clo, chi = deg_bounds(th)
    whi = chi + shi; wlo = clo + slo
    print('g at %s deg in [%.5f, %.5f]' % (th, float(whi * (2 - s * whi) - s), float(wlo * (2 - s * wlo) - s)))
print('XA_FACTS PASS' if ok else 'XA_FACTS FAIL')
