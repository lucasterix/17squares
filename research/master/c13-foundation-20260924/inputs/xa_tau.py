"""xa_tau.py -- own exact check (Fractions) that the root tilt interval used by the independent certifier run
on [9/10,27/2]^4 encloses the degree box: tau0 <= tan(0.45 deg) and tau1 >= tan(6.75 deg) (tilt = 2 atan tau),
and that the initial e-box half-width is >= r(t1) w(t1) at the exact rational rotation of tau1.
pi is bracketed with Machin's formula pi/4 = 4 atan(1/5) - atan(1/239) (alternating series, consecutive partial
sums bracket the limit); tan via alternating Taylor brackets of sin and cos.  Expected: XA_TAU PASS."""
import json, sys
from fractions import Fraction as Fr

def atan_br(x, n=40):
    S = []; a = Fr(0); t = x
    for k in range(n):
        a += t / (2 * k + 1) if k % 2 == 0 else -t / (2 * k + 1); S.append(a); t *= x * x
    return min(S[-2:]), max(S[-2:])

a5, b5 = atan_br(Fr(1, 5)); a239, b239 = atan_br(Fr(1, 239))
PI_LO = 4 * (4 * a5 - b239); PI_HI = 4 * (4 * b5 - a239)
assert Fr(3141592653, 10 ** 9) < PI_LO < PI_HI < Fr(3141592654, 10 ** 9)

def sc(x, n=30):
    S = []; a = Fr(0); t = x
    for k in range(n):
        a += t if k % 2 == 0 else -t; S.append(a); t = t * x * x / ((2 * k + 2) * (2 * k + 3))
    C = []; a = Fr(0); t = Fr(1)
    for k in range(n):
        a += t if k % 2 == 0 else -t; C.append(a); t = t * x * x / ((2 * k + 1) * (2 * k + 2))
    return min(S[-2:]), max(S[-2:]), min(C[-2:]), max(C[-2:])

def tan_lo(deg):
    slo, _, _, chi = sc(Fr(deg) * PI_LO / 180); return slo / chi
def tan_hi(deg):
    _, shi, clo, _ = sc(Fr(deg) * PI_HI / 180); return shi / clo

ok = True
for f in sys.argv[1:]:
    J = json.load(open(f))
    for o in J['root_node']:
        t0, t1 = Fr(o[0]), Fr(o[1]); E = [Fr(x) for x in o[4:8]]
        s = Fr(3937, 4000); q = 1 + t1 * t1; c = (1 - t1 * t1) / q; sn = 2 * t1 / q; w = c + sn
        R = (s * w - 1) / 2 * w
        good = (t0 <= tan_lo(Fr(9, 20)) and t1 >= tan_hi(Fr(27, 4)) and E[0] == -E[1] and E[2] == -E[3]
                and E[1] == E[3] and E[1] >= R)
        ok &= good
    print(f.split('/')[-1], 'root', J['root'], 'tau interval encloses [0.45, 6.75] half-deg and e-box >= R:', good)
print('pi in [%.12f, %.12f]' % (float(PI_LO), float(PI_HI)))
print('XA_TAU PASS' if ok else 'XA_TAU FAIL')
