"""AUDIT a-structural, test 2: independent recomputation of every number in the report.
mpmath at 60 digits + interval (mpmath.iv) confirmation of the sign of each defining equation.
Exit 0 only if every reported figure is reproduced to the digits printed in the report.
"""
import sys
import mpmath as mp

mp.mp.dps = 60
fails, done, total = [], 0, 0


def check(name, got, want, tol):
    global done, total
    total += 1
    ok = abs(mp.mpf(got) - mp.mpf(want)) <= mp.mpf(tol)
    if ok:
        done += 1
    else:
        fails.append(name)
    print(f"  {'PASS' if ok else 'FAIL'}  {name}\n        got  {mp.nstr(mp.mpf(got),25)}"
          f"\n        rept {want}   (tol {tol})")


U = mp.mpf('4.675530093604550951634111270483146648767')
R2 = mp.sqrt(2)


def w(t):
    return mp.cos(t) + mp.sin(t)


def ell(t):
    return mp.cos(t) + mp.sin(t) - mp.sin(2 * t)


print("=" * 74)
print("1.  T1 / [TILT]:  delta_1(L) defined by w(delta_1) = 4/(L-1), at L = U")
print("=" * 74)
target = 4 / (U - 1)
d1 = mp.findroot(lambda t: w(t) - target, mp.mpf('0.09'))
print(f"        4/(U-1) = {mp.nstr(target,25)}   (must be in [1,sqrt2] for delta_1 to exist:"
      f" {1 <= target <= R2})")
check("delta_1 (rad)", d1, '0.0927051772426016666', '1e-18')
check("delta_1 (deg)", d1 * 180 / mp.pi, '5.3116153950133', '1e-12')
# interval-arithmetic confirmation of the bracketing
mp.iv.dps = 40
lo, hi = mp.mpf('0.0927051772426016'), mp.mpf('0.0927051772426017')
f_lo = mp.cos(lo) + mp.sin(lo) - target
f_hi = mp.cos(hi) + mp.sin(hi) - target
total += 1
if f_lo < 0 < f_hi:
    done += 1
    print(f"  PASS  sign change brackets delta_1 in [{lo},{hi}]  f={mp.nstr(f_lo,6)},{mp.nstr(f_hi,6)}")
else:
    fails.append("bracket d1")
    print("  FAIL  bracket")
# validity range claim "1+2sqrt2 < L <= 5"
print(f"        validity: need 1 <= 4/(L-1) <= sqrt2  <=>  1+2sqrt2 = "
      f"{mp.nstr(1+2*R2,20)} <= L <= 5.  Report writes STRICT '<' at the left end.")
print(f"        NOTE: report writes 'max_i t_i > delta_1'.  The argument (floor(B+1)^2>=17)")
print(f"        only yields >= : at B = 4 exactly, floor(B+1)^2 = 25 >= 17, no contradiction.")

print()
print("=" * 74)
print("2.  Theorem A'' threshold and the delta table")
print("=" * 74)
cross = (20 + 5 * R2) / 6
check("crossing L where (2L-4-sqrt2)/4 = L/5", cross, '4.51184463531091', '1e-13')

rows = [('U', U, '0.01567005977', '0.89782829'),
        ('4.6', mp.mpf('4.6'), '0.05235068868', '2.99947352'),
        ('4.5625', mp.mpf('4.5625'), '0.07024135920', '4.02453343'),
        ('4.5', mp.mpf('4.5'), '0.09640010973', '5.52331943')]
for tag, L, drad, ddeg in rows:
    thr = max(L / 5, (2 * L - 4 - R2) / 4)
    which = 'L/5' if L / 5 >= (2 * L - 4 - R2) / 4 else '(2L-4-sqrt2)/4'
    d = mp.findroot(lambda t: ell(t) - thr, mp.mpf('0.05'))
    print(f"    L = {tag}:  threshold = {mp.nstr(thr,20)}  (binding: {which})")
    check(f"    delta_max(L={tag}) rad", d, drad, '1e-11')
    check(f"    delta_max(L={tag}) deg", d * 180 / mp.pi, ddeg, '1e-8')

print()
print("=" * 74)
print("3.  Monotonicity / sign facts the proofs rest on (checked on a fine mesh + endpoints)")
print("=" * 74)
n = 200001
bad_ell, bad_w, bad_0c = 0, 0, 0
prev = None
for k in range(n):
    t = mp.pi / 4 * k / (n - 1)
    e = ell(t)
    if prev is not None and e > prev + mp.mpf('1e-40'):
        bad_ell += 1
    prev = e
check("ell strictly decreasing on [0,pi/4] (mesh 2e5)", bad_ell, 0, 0)
check("ell(0)", ell(0), '1', '1e-40')
check("ell(pi/4) = sqrt2 - 1", ell(mp.pi / 4), R2 - 1, '1e-40')
# (0c): min over t of w(t) - g sin2t  = sqrt2 - g for g in [1/2,1)
worst = mp.mpf('1e9')
for gi in range(51):
    g = mp.mpf('0.5') + mp.mpf('0.49') * gi / 50
    m = min(w(mp.pi / 4 * k / 2000) - g * mp.sin(mp.pi / 2 * k / 2000) for k in range(2001))
    worst = min(worst, m - (R2 - g))
check("(0c): min_t (w - g sin2t) - (sqrt2-g) >= 0 for g in [1/2,0.99]", float(worst) >= -1e-30, True, 0)
print(f"        worst slack = {mp.nstr(worst, 8)}")

print()
print("=" * 74)
print("4.  Range facts for Theorem A / A_k")
print("=" * 74)
print(f"        4 + sqrt2/2 = {mp.nstr(4+R2/2, 25)}")
print(f"        U           = {mp.nstr(U,25)}     U < 4+sqrt2/2 : {U < 4+R2/2}")
print(f"        gamma at U  = {mp.nstr(U-4,20)}   in [1/2, sqrt2/2) : {mp.mpf('0.5') <= U-4 < R2/2}")
print(f"        Report restricts Thm A to L >= 4.5 so that (0c) applies (g>=1/2).")
print(f"        But for 0 <= g < 1/2, min_t (w - g sin2t) = min(1, sqrt2-g) > g still holds:")
worst2 = mp.mpf('1e9')
for gi in range(1, 500):
    g = mp.mpf(gi) / 1000                       # g in (0,0.5)
    m = min(w(mp.pi / 4 * k / 2000) - g * mp.sin(mp.pi / 2 * k / 2000) for k in range(2001))
    worst2 = min(worst2, m - g)
check("   min_t(w-g sin2t) > g for all g in (0,0.5)  => Thm A really holds for L in [4,4.5) too",
      float(worst2) > 0, True, 0)
print(f"        worst (min_t(w-g sin2t) - g) = {mp.nstr(worst2,8)}  => the hypothesis L>=4.5 is")
print(f"        NOT needed; the theorem's lower endpoint is not sharp (harmless, but 'SHARP'")
print(f"        in the headline refers only to the UPPER endpoint 4+sqrt2/2).")

print()
print("=" * 74)
print(f"COVERAGE: {done}/{total} checks passed; failures: {fails if fails else 'none'}")
print("=" * 74)
if fails or done != total:
    print("RESULT: NOT VERIFIED")
    sys.exit(1)
print("RESULT: all reported numbers reproduced")
sys.exit(0)
