"""Resolver sc1-audit-f1, part E (COMPUTED_RIGOROUS continuum statement on one explicit box).
Claim: for EVERY orientation pair (theta1, theta2) with u_j = tan(theta_j/2) in the producer's (0,45)-control box
    B45 = [-1/200000, 1/200000] x [33461/80782 - 1/200000, 33461/80782 + 1/200000],
every pair of centres satisfying containment + eq:box of cell (0,0) (NO rectangles; cell (0,0) has no Lemma-2 quadrants)
gives overlapping squares.  So the producer's 'rectangles disabled => FAIL (-9.8e-6)' on B45 is enclosure slack only.
Method (own implementation of the enclosure written in SAME_CELL.tex Sec. 3; nothing imported from family-B):
  eps_j = 2 max((hi-c)/(1+hi c), (c-lo)/(1+c lo)) >= |theta_j - theta_j^c| (atan x <= x, monotone in u);
  w_min: 1 if 0 in box else the smaller endpoint value (w concave on [0,pi/2], symmetric about pi/4);
  f_min = f(w_max) with w_max the larger endpoint value, or q2 - gamma if the box reaches |u| >= 41421/10^5
  (q2 = 141421356/10^8 < sqrt2, f decreasing on [1, sqrt2]);  outer box [max(w_min/2, ks+f_min/2), min(V-w_min/2,(k+1)s+d-f_min/2)]
  (similarly in y) contains every admissible centre for every theta_j in the box;
  branch bound: sigma n(theta).(z1-z2) <= sigma n_c.(z1-z2) + eps_n |z1-z2| <= [max_{box1} sigma n_c.z1 - min_{box2} sigma n_c.z2] + eps_n Dg,
  c_n(theta) >= c_n^c - (sqrt2/2)(eps1+eps2) >= c_n^c - (3/4)(eps1+eps2)  (W is sqrt2-Lipschitz), Dg^2 >= max |z1-z2|^2.
  Sub-box excluded iff every one of the 8 branch bounds is < c_n^c - (3/4)(eps1+eps2).  The sub-boxes tile B45 exactly.
Replay: /opt/homebrew/bin/python3 continuum_045.py     Expected: N=1 FAIL (reproduces -9.8215e-6), N=16 all 256 sub-boxes OK.
"""
import json, os, sys
from fractions import Fraction as Fr
from math import isqrt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sc1f1_kernel as K
V, s, d, gam, D = K.V, K.s, K.d, K.gam, K.D
q2, q2u, U45 = Fr(141421356, 10 ** 8), Fr(141421357, 10 ** 8), Fr(41421, 10 ** 5)
assert q2 * q2 < 2 < q2u * q2u
assert 2 * U45 / (1 - U45 * U45) < 1          # theta(41421/10^5) < pi/4, so any box not reaching it lies below 45 deg
f_of = lambda w: w - gam * (w * w - 1)
w_u = lambda u: K.wf(*K.frame(u))[0]


def wbounds(lo, hi):
    wmin = Fr(1) if lo <= 0 <= hi else min(w_u(lo), w_u(hi))
    if max(abs(lo), abs(hi)) >= U45:
        fmin = q2 - gam
    else:
        fmin = f_of(max(w_u(lo), w_u(hi)))
    return wmin, fmin


def eps_of(lo, hi):
    c = (lo + hi) / 2
    assert 1 + hi * c > 0 and 1 + c * lo > 0
    return c, max(2 * (hi - c) / (1 + hi * c), 2 * (c - lo) / (1 + c * lo))


def robust_rectfree(k, r, b1, b2):
    (c1u, e1), (c2u, e2) = eps_of(*b1), eps_of(*b2)
    (wm1, fm1), (wm2, fm2) = wbounds(*b1), wbounds(*b2)
    bx = []
    for wm, fm in ((wm1, fm1), (wm2, fm2)):
        bx.append((max(wm / 2, k * s + fm / 2), min(V - wm / 2, (k + 1) * s + d - fm / 2),
                   max(wm / 2, r * s + fm / 2), min(V - wm / 2, (r + 1) * s + d - fm / 2)))
    if any(b[0] > b[1] or b[2] > b[3] for b in bx):
        return True, None
    dx = max(bx[0][1] - bx[1][0], bx[1][1] - bx[0][0], 0); dy = max(bx[0][3] - bx[1][2], bx[1][3] - bx[0][2], 0)
    q = dx * dx + dy * dy; Dg = Fr(isqrt(q.numerator * q.denominator) + 1, q.denominator); assert Dg * Dg >= q
    c1, s1 = K.frame(c1u); c2, s2 = K.frame(c2u)
    cn = Fr(1, 2) + (abs(c1 * c2 + s1 * s2) + abs(s1 * c2 - c1 * s2)) / 2 - Fr(3, 4) * (e1 + e2)
    sup = lambda b, n: max(n[0] * x + n[1] * y for x in (b[0], b[1]) for y in (b[2], b[3]))
    worst = None
    for n, en in (((c1, s1), e1), ((-s1, c1), e1), ((c2, s2), e2), ((-s2, c2), e2)):
        for sg in (1, -1):
            nn = (sg * n[0], sg * n[1])
            m = cn - (sup(bx[0], nn) + sup(bx[1], (-nn[0], -nn[1])) + en * Dg)
            worst = m if worst is None or m < worst else worst
    return worst > 0, worst


h = Fr(1, 200000); u45 = Fr(33461, 80782)
B1 = (-h, h); B2 = (u45 - h, u45 + h)
res = {}
for N in (1, 16):
    okc = 0; mn = None
    for i in range(N):
        for j in range(N):
            b1 = (B1[0] + (B1[1] - B1[0]) * i / N, B1[0] + (B1[1] - B1[0]) * (i + 1) / N)
            b2 = (B2[0] + (B2[1] - B2[0]) * j / N, B2[0] + (B2[1] - B2[0]) * (j + 1) / N)
            ok, m = robust_rectfree(0, 0, b1, b2)
            okc += ok; mn = m if mn is None or (m is not None and m < mn) else mn
    res[str(N)] = {'subboxes': N * N, 'excluded': okc, 'min_margin_float': float(mn)}
    print('N=%d: %d/%d sub-boxes excluded without rectangles; min robust margin %.6e' % (N, okc, N * N, float(mn)), flush=True)
ok_all = res['16']['excluded'] == 256 and res['1']['excluded'] == 0
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
json.dump(res, open(os.path.join(HERE, 'out', 'continuum_045.json'), 'w'), indent=1)
print('CONTINUUM (0,45) BOX, RECTANGLE-FREE:', 'PASS (whole producer box excluded without rectangles; N=1 fails only by slack)' if ok_all else 'FAIL')
