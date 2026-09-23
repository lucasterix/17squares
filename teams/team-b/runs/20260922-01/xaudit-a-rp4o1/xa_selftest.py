"""xa_selftest.py -- sanity and mutation tests for xa_o1_check.py (Team B xaudit-a-rp4o1).

1. Kernel self-tests at exactly known values: sin(pi/3)=sqrt3/2 (t=30 deg),
   sin(pi/6)=1/2 (t=15 deg), sin(pi/4)^2=1/2 via cos, tan(22.5 deg)=sqrt2-1.
2. Mutation test: the displayed constants of CHORD_CORE_THEOREM.tex are
   rounded to 10^-9 in the safe direction.  Moving each one by 10^-9 in the
   UNSAFE direction must make the corresponding predicate FAIL (lower bounds
   a,b,S,Z raised; upper bound E lowered, when E>0).  A predicate with a wrong
   direction would accept both; this shows the checks are sharp and oriented.
Replay: python xa_selftest.py      (expected last line: SELFTEST PASS)
"""
from fractions import Fraction as Fr
from xa_o1_check import (sin2t, cos2t, tan_t_upper, recip_w_ge, ell_ge, e_le, C_ROWS, V)

def enc_contains_sq(enc, target):     # enc of a nonnegative quantity whose square is target
    lo, hi = enc; return lo >= 0 and lo * lo <= target <= hi * hi

assert enc_contains_sq(sin2t('30', 'deg'), Fr(3, 4))
lo, hi = sin2t('15', 'deg'); assert lo <= Fr(1, 2) <= hi and hi - lo < Fr(1, 10 ** 90)
lo, hi = cos2t('15', 'deg'); assert enc_contains_sq((lo, hi), Fr(3, 4))
t = tan_t_upper('22.5', 'deg'); assert (t + 1) ** 2 >= 2 and (t + 1 - Fr(1, 10 ** 80)) ** 2 < 2
print('kernel self-tests at known values: PASS')

eps = Fr(1, 10 ** 9)
fails = []
for row in C_ROWS:
    name, d, du, beta, H, a, b, S, E, Z = row
    H, a, b, S, E, Z = map(Fr, (H, a, b, S, E, Z)); R = V - 4 * H
    sd, sb = sin2t(d, du), sin2t(beta, 'deg')
    base = [recip_w_ge(a, sd), recip_w_ge(b, sb), ell_ge(S, H, sd), ell_ge(2 * Z, R, sb), e_le(E, H, sd)]
    mut = [recip_w_ge(a + eps, sd), recip_w_ge(b + eps, sb), ell_ge(S + eps, H, sd),
           ell_ge(2 * (Z + eps), R, sb), (e_le(E - eps, H, sd) if E > 0 else None)]
    ok = all(base) and not any(m for m in mut if m is not None)
    print(name, 'base', base, 'mutated(unsafe side)', mut, 'OK' if ok else 'PROBLEM')
    if not ok: fails.append(name)
print('SELFTEST PASS' if not fails else f'SELFTEST FAIL {fails}')
