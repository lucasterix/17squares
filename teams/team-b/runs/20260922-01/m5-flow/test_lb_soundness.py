"""Soundness test (exact, randomized; a test, not a certificate) for the lower-bound
functions used by certify_m6.py / certify_refined.py.

For random squares with RATIONAL cos/sin (Pythagorean tilts tan(t/2)=m in (delta,beta)),
random admissible centres x (wall-feasible), random phase c in the row-F1 window and
random boxes containing x, check exactly that
   E.lb_chord(K, box, inJ, L)   <= actual chord on line L   (inJ: L in K_R),
   point_lb(K, box, s, s)        <= actual chord at a probe point s,
   g(w_beta^+, (p'-p)/2)        <= actual chord of a pinned square at the midpoint.
Replay: python test_lb_soundness.py   -> 'LB SOUNDNESS OK: N checks'
"""
import random
from fractions import Fraction as F
import certify_m5 as C
import certify_m6 as E
import certify_refined as RR

V = C.V
rng = random.Random(20260922)
K0 = E.row_constants('F1')
S = K0['S']
m_lo = F(8, 1000)       # tan(delta/2) ~ 0.0078127 < 0.008
m_hi = F(7238, 100000)  # 2 atan(0.07238) < 8.28 deg


def square(m):
    c = (1 - m * m) / (1 + m * m); s = 2 * m / (1 + m * m)
    return c, s, c + s


def chord(c, s, w, u):
    u = abs(u)
    if u >= w / 2:
        return F(0)
    return min(1 / c, (w / 2 - u) / (c * s))


def rand_frac(lo, hi, den=10 ** 6):
    return lo + (hi - lo) * F(rng.randrange(den + 1), den)


checks = 0
assert C.trig(C.ROWS[0][3], 'deg')[1][0] > 2 * m_hi / (1 + m_hi ** 2)   # sin t < sin beta
assert 2 * m_lo / (1 + m_lo ** 2) > C.trig('1/64', 'rad')[1][1]         # sin t > sin delta
for trial in range(4000):
    m = rand_frac(m_lo, m_hi)
    c, s, w = square(m)
    x = rand_frac(w / 2, V - w / 2)
    cc = rand_frac(K0['c_lo'], K0['c_hi'])
    q = [cc + j * S for j in range(4)]; r = [V - t for t in q]
    lines = [q[0], r[3], q[1], r[2], q[2], r[1], q[3], r[0]]
    K = dict(K0)
    # boxes containing x; line intervals are the true window intervals (contain cc)
    wlo = K['wd_lo'] / 2
    xlo = max(wlo, x - rand_frac(F(0), F(1, 20)))
    xhi = min(V - wlo, x + rand_frac(F(0), F(1, 20)))
    lR = C.ell(K['R'], w) / 2
    for L in range(8):
        inJ = abs(x - lines[L]) < lR
        lb = E.lb_chord(K, (xlo, xhi), inJ, L)
        act = chord(c, s, w, x - lines[L])
        assert lb <= act or (inJ and lb == K['R'] and act > K['R']), (trial, L, lb, act)
        checks += 1
    sp = rand_frac(F(1, 2), V - F(1, 2))
    lb = RR.point_lb(K, (xlo, xhi), sp, sp)
    assert lb <= chord(c, s, w, x - sp); checks += 1
    # pinned midpoint bound
    p1 = x; p2 = x + rand_frac(F(88, 100), F(95, 100))
    if p2 <= V - w / 2:
        mu = (p1 + p2) / 2
        assert E.g(K['wb_hi'], (p2 - p1) / 2) <= chord(c, s, w, mu - p1); checks += 1
# targeted wall test: centres within 0.03 of a wall-touching position, boxes reaching the wall piece
for trial in range(4000):
    m = rand_frac(m_lo, m_hi)
    c, s, w = square(m)
    left = trial % 2 == 0
    x = w / 2 + rand_frac(F(0), F(3, 100)) if left else V - w / 2 - rand_frac(F(0), F(3, 100))
    cc = rand_frac(K0['c_lo'], K0['c_hi'])
    q = [cc + j * S for j in range(4)]; r = [V - t for t in q]
    lines = [q[0], r[3], q[1], r[2], q[2], r[1], q[3], r[0]]
    K = dict(K0)
    wlo = K['wd_lo'] / 2
    xlo = max(wlo, x - rand_frac(F(0), F(1, 50)))
    xhi = min(V - wlo, x + rand_frac(F(0), F(1, 50)))
    lR = C.ell(K['R'], w) / 2
    for L in range(8):
        inJ = abs(x - lines[L]) < lR
        lb = E.lb_chord(K, (xlo, xhi), inJ, L)
        act = chord(c, s, w, x - lines[L])
        assert lb <= act, ('wall', trial, L, float(lb), float(act))
        checks += 1
print('LB SOUNDNESS OK: %d checks' % checks)
