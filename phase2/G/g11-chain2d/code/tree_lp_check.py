"""second code path for the tree identities: for random (theta, phi) the LP  min L  over the centres of the
squares of ONE tree, subject only to that tree's relations (explicit directions) and walls, must equal the root
of the closed-form closure (W1=0, W2=0, chain, Burns h) in L.  Float (HiGHS) vs mpmath closed forms.
Negative control: dropping one relation of the tree must lower the LP value (the relation is load-bearing).
exit 0 iff all max deviations < 1e-7 and all negative controls fire."""
import sys, math, random
import numpy as np
import mpmath as mp
from g11core import lp_bound, omega_dir

mp.mp.dps = 30


def closed_forms(th, ph):
    c, s = mp.cos(th), mp.sin(th); cp, sp_ = mp.cos(ph), mp.sin(ph)
    sig = sp_ * c - cp * s; kap = cp * c + sp_ * s
    Ls = mp.mpf(1)  # W are affine in L: solve W(L)=0 via two evaluations

    def W(Lv):
        P3 = -s * (Lv - 2) + c + mp.mpf(3) / 2
        P8 = -s * (Lv - 1) + 2 * c + mp.mpf(3) / 2
        P0 = -s * Lv + 2 * c + (c + s)**2 / 2 + 1
        Yq = 1 + (P3 + mp.mpf(1) / 2 + s) / c
        Xr = (c * (Lv - 1) - P0 - mp.mpf(1) / 2) / s - 1
        W1 = (Xr - 1) * cp + (Lv - 1 - Yq) * sp_ - 1
        alo = cp + Yq * sp_ + mp.mpf(1) / 2
        bhi = -sp_ + cp * (Lv - 1) - mp.mpf(1) / 2
        W2 = sig * (alo + mp.mpf(1) / 2) + kap * (bhi - mp.mpf(1) / 2) - P8 - mp.mpf(1) / 2
        return W1, W2
    a1, a2 = W(mp.mpf(4)); b1, b2 = W(mp.mpf(5))
    L1 = 4 - a1 / (b1 - a1); L2 = 4 - a2 / (b2 - a2)
    f = (3 + 2 * c + 3 * s) / (c + s)
    return float(L1), float(L2), float(f)


def e1_tree_rels(th, ph, which):
    """relations (i,j,nx,ny,h) of the W1 / W2 / chain trees in E1's labelling (squares: frame axis, block th, 7 at ph)."""
    ang = {i: 0.0 for i in range(17)}
    for k in (0, 3, 4, 5, 8, 13):
        ang[k] = th
    ang[7] = ph
    u = (math.cos(th), math.sin(th)); v = (-math.sin(th), math.cos(th))
    e1 = (math.cos(ph), math.sin(ph)); e2 = (-math.sin(ph), math.cos(ph))
    ex, ey = (1.0, 0.0), (0.0, 1.0)

    def rel(i, j, n):
        return (i, j, n[0], n[1], 0.5 * (omega_dir(ang[i], n) + omega_dir(ang[j], n)), 0.0)
    R = []
    if which in ('W1', 'W2'):
        # struts and sliders
        R += [rel(12, 11, ex), rel(12, 13, v), rel(13, 3, v), rel(3, 15, v)]
        R += [rel(11, 16, ey), rel(16, 5, ey), rel(5, 0, v), rel(0, 10, v)]
    if which == 'W1':
        R += [rel(15, 7, e1), rel(7, 10, e1)]
    if which == 'W2':
        R += [rel(16, 4, v), rel(4, 8, v), rel(8, 7, v), rel(15, 7, e1), rel(7, 1, e2)]
    if which == 'chain':
        R += [rel(2, 6, ey), rel(6, 3, u), rel(3, 8, u), rel(8, 0, u), rel(0, 14, u)]
    wax = np.array([abs(math.cos(ang[i])) + abs(math.sin(ang[i])) for i in range(17)])
    return wax, R


random.seed(11)
maxdev = {'W1': 0.0, 'W2': 0.0, 'chain': 0.0}
nc_ok = True
N = 60
for trial in range(N):
    th = math.radians(random.uniform(44, 56)); ph = math.radians(random.uniform(30, 43))
    L1, L2, f = closed_forms(th, ph)
    for which, ref in (('W1', L1), ('W2', L2), ('chain', f)):
        wax, R = e1_tree_rels(th, ph, which)
        v = lp_bound(wax, R)
        maxdev[which] = max(maxdev[which], abs(v - ref))
        if trial < 10:
            # negative control: drop the last relation (the root link) -> LP must drop strictly
            v2 = lp_bound(wax, R[:-1])
            if not (v2 < ref - 1e-4):
                nc_ok = False
                print('NC failed', which, v2, ref)
print('max |LP(tree relations) - closed form|:', maxdev)
print('negative controls (dropping root link lowers the bound):', nc_ok)
ok = all(d < 1e-7 for d in maxdev.values()) and nc_ok
print('ALL_OK', ok)
sys.exit(0 if ok else 1)
