"""Soundness self-test of the adversary's own box code (adv_box) on ACTUAL one-dimensional
configurations (exact; a test, not a certificate).  Row F1 (optionally any row).

Part A (lower bounds): random squares with rational Pythagorean tilts in (delta, beta], centres
anywhere wall-admissible (half of them within 0.03 of a wall), random boxes containing the centre,
random target intervals (the eight line intervals, the 49 probe points, random points in
[0.5, 1.2] and intervals overlapping the box); assert  lb_generic(box, [l1,l2]) <= actual chord at
|x - L| for a random L in [l1,l2] (exact Fractions).

Part B (end to end): m in 6..12 T squares (pinned in the pin intervals with the TRUE chain gaps
(1/w_i+1/w_{i+1})/2, extras anywhere, 40% pressed to a wall), actual phase c in the window,
actual J-sets; the pair vector a is grown greedily at random while the ACTUAL budgets (A chords
= H, actual T chords) hold on the eight lines, at the 49 probes and at the pinned midpoints.
Then (i) Case.dead(box) is None for the point box and for random boxes containing the point,
(ii) shave() keeps the point, (iii) refute() from the initial box does NOT return True.
Usage: python adv_selftest.py [ROW] [NA] [NB] [SEED]
"""
import sys, random
from fractions import Fraction as F
import adv_kernel as AK
import adv_box as AB

row = sys.argv[1] if len(sys.argv) > 1 else 'F1'
NA_ = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
NB_ = int(sys.argv[3]) if len(sys.argv) > 3 else 300
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 777
rng = random.Random(SEED)
# negative controls for THIS test: env ADV_MUTANT=name patches adv_box in an unsafe direction
import os
MUT = os.environ.get('ADV_MUTANT', '')
if MUT == 'G_plus1pct':
    _G0 = AB._G
    AB._G = lambda W, u, h, o, z: min(o, _G0(W, u, h, o, z) * (F(101, 100) if isinstance(W, F) else 1.01))
elif MUT == 'wall_left_end':
    _W0 = AB._wall_piece
    def _wp(a, e, L1, L2, wb, h, o, z, n):
        if e <= L1 and L2 < o:
            return AB._G(2 * a, L2 - a, h, o, z)
        return _W0(a, e, L1, L2, wb, h, o, z, n)
    AB._wall_piece = _wp
elif MUT == 'mid_min_corner':
    def _lbg(p, q, l1, l2, V_, wb, hw, h, o, z, n):
        u = min(abs(p - l1), abs(p - l2), abs(q - l1), abs(q - l2))
        return AB._G(min(wb, 2 * q, 2 * (V_ - p)), u, h, o, z)
    AB.lb_generic = _lbg
R = AB.Row(row)
if MUT == 'lRout_large':
    R.lRout = R.lRin
elif MUT == 'chain_b_plus':
    R.b = R.b + F(1, 100)
elif MUT == 'dense_raise_either':
    _init0 = AB.Case.__init__
    def _init(self, row_, Js, a, dense, mid=True):
        _init0(self, row_, Js, a, dense, mid)
        if dense:
            for i, J in enumerate(self.Js):
                for t in range(49):
                    self.raise_[i][8 + t] = (t // 7) in J or (t // 7 + 1) in J
    AB.Case.__init__ = _init
if MUT:
    print('MUTANT', MUT)
K = R.K
V = AK.V
dcl, dch, dsl, dsh = AK.angle_enc(AK.ROW_CHOICES[row][0], AK.ROW_CHOICES[row][1])
bcl, bch, bsl, bsh = AK.angle_enc(AK.ROW_CHOICES[row][2], 'deg')


def rf(lo, hi, den=10 ** 6):
    return lo + (hi - lo) * F(rng.randrange(den + 1), den)


def rand_square(near_beta=False):
    """rational Pythagorean tilt with delta < t <= beta (checked exactly via sin t)."""
    while True:
        tau = rf(F(0), F(1, 10)) if not near_beta else rf(F(6, 100), F(1, 10))
        s = 2 * tau / (1 + tau * tau); c = (1 - tau * tau) / (1 + tau * tau)
        if dsh < s <= bsl:
            return c, s, c + s


def chord(T, u):
    c, s, w = T
    u = abs(u)
    if u >= w / 2:
        return F(0)
    return min(1 / c, (w / 2 - u) / (c * s))


# ------------------------------------------------------------------ Part A
nA = 0
for trial in range(NA_):
    T = rand_square()
    w = T[2]
    if trial % 2:
        x = rf(w / 2, w / 2 + F(3, 100)) if trial % 4 == 1 else rf(V - w / 2 - F(3, 100), V - w / 2)
    else:
        x = rf(w / 2, V - w / 2)
    xlo = max(R.wd / 2, x - rf(F(0), F(1, 10)))
    xhi = min(V - R.wd / 2, x + rf(F(0), F(1, 10)))
    if trial % 7 == 0:
        xlo = xhi = x
    kind = trial % 4
    if kind == 0:
        l1, l2 = R.LINT[rng.randrange(8)]
    elif kind == 1:
        l1 = l2 = R.TGT[8 + rng.randrange(49)][0]
    elif kind == 2:
        l1 = rf(F(1, 2), F(12, 10)); l2 = l1 + rf(F(0), F(1, 100))
        if rng.random() < 0.5:
            l1, l2 = V - l2, V - l1
    else:
        l1 = rf(xlo - F(1, 5), xhi + F(1, 5)); l2 = l1 + rf(F(0), F(1, 20))
    L = rf(l1, l2)
    lb = R.lb_exact(xlo, xhi, l1, l2)
    act = chord(T, x - L)
    assert lb <= act, ('LB UNSOUND', trial, [str(v) for v in (x, xlo, xhi, l1, l2, L, lb, act)])
    lbf = R.lb_float(float(xlo), float(xhi), float(l1), float(l2))
    assert lbf <= float(act) + 1e-9, ('float LB off', trial)
    nA += 1

# ------------------------------------------------------------------ Part B
S = K['S']
nB = 0; skipped = 0; nz = 0; boxes = 0
while nB < NB_:
    m = rng.randrange(6, 13)
    Ts = [rand_square(True) for _ in range(3)] + [rand_square() for _ in range(m - 3)]
    xs = [rf(R.Pm[0], R.Pp[0])]
    ok = True
    for k in (1, 2):
        lo = max(R.Pm[k], xs[-1] + (1 / Ts[k - 1][2] + 1 / Ts[k][2]) / 2)
        if lo > R.Pp[k]:
            ok = False; break
        xs.append(rf(lo, R.Pp[k]))
    if not ok:
        skipped += 1; continue
    for T in Ts[3:]:
        w = T[2]; u = rng.random()
        if u < 0.2:
            xs.append(w / 2 + rf(F(0), F(1, 100)))
        elif u < 0.4:
            xs.append(V - w / 2 - rf(F(0), F(1, 100)))
        else:
            xs.append(rf(w / 2, V - w / 2))
    c = rf(K['c_lo'], K['c_hi'])
    Ls = [AK.line_at(K, L, c) for L in range(8)]
    Js = []
    for T, x in zip(Ts, xs):
        half = AK.ell(R.R, T[2]) / 2
        Js.append(tuple(L for L in range(8) if abs(x - Ls[L]) < half))
    good = all(set(J) >= need for J, need in zip(Js[:3], ({1, 2}, {3, 4}, {5, 6})))
    good = good and all(len(J) >= 2 and J == tuple(range(J[0], J[-1] + 1)) for J in Js)
    if not good:
        skipped += 1; continue
    lineT = [sum(chord(T, x - Ls[L]) for T, x in zip(Ts, xs)) for L in range(8)]
    probeT = [sum(chord(T, x - s) for T, x in zip(Ts, xs)) for k in range(7) for s in R.PROBES[k]]
    mids = []
    for i1, i2 in ((0, 1), (1, 2)):
        mu = (xs[i1] + xs[i2]) / 2
        for k in range(7):
            if Ls[k] < mu < Ls[k + 1]:
                mids.append((k, sum(chord(T, x - mu) for T, x in zip(Ts, xs))))
    def fits(a):
        n = [0] * 8
        for k, v in enumerate(a):
            n[k] += v; n[k + 1] += v
        return (all(R.H * n[L] + lineT[L] <= V for L in range(8))
                and all(R.H * a[t // 7] + probeT[t] <= V for t in range(49))
                and all(R.H * a[k] + ld <= V for k, ld in mids))
    if not fits([0] * 7):
        skipped += 1; continue
    a = [0] * 7
    order = list(range(7)); rng.shuffle(order)
    for k in order:
        while True:
            a[k] += 1
            if not fits(a):
                a[k] -= 1; break
    if any(a):
        nz += 1
    for dense in (False, True):
        C = AB.Case(R, Js, a, dense)
        pt = [(x, x) for x in xs]
        assert C.dead(pt) is None, ('POINT REFUTED', dense, m, a, [str(x) for x in xs], Js)
        for _ in range(3):
            bx = [(max(R.wd / 2, x - rf(F(0), F(1, 20))), min(V - R.wd / 2, x + rf(F(0), F(1, 20)))) for x in xs]
            for k in range(3):
                bx[k] = (max(bx[k][0], R.Pm[k]), min(bx[k][1], R.Pp[k]))
            assert C.dead(bx) is None, ('BOX REFUTED', dense, m, a)
            sb = C.shave(C.propagate(bx))
            assert sb is not None and all(lo <= x <= hi for (lo, hi), x in zip(sb, xs)), ('SHAVE LOST POINT', dense, m, a)
            boxes += 1
        init = C.propagate(C.init_box())
        assert all(lo <= x <= hi for (lo, hi), x in zip(init, xs)), ('INIT BOX MISSES POINT', m, Js)
        res = C.refute(max_nodes=60)
        assert res[0] is not True, ('CASE WITH ACTUAL POINT REFUTED', dense, m, a, Js)
    nB += 1
print('ADV SELFTEST OK (%s): part A %d LB checks; part B %d instances (%d with a != 0), %d random boxes, '
      'refute() never succeeds on a case with an actual point; skipped draws %d' % (row, nA, nB, nz, boxes, skipped))
