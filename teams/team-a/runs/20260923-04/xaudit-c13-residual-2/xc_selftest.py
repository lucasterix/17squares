"""xc_selftest.py -- exact soundness self-test of the auditor's certifier predicates (xc_cert.py) and an
exact random test of Lemmas FREE and SIDE of C13_RESIDUAL2.txt (own code; not part of any proof).

For random exact configurations (rational tau = tan(t/2), t in ~[0.9, 17] deg; sign; corner kappa;
offset e = u n1(t) + v n2(t) with u, v in [-r(t), r(t)], i.e. e in F_t; boundary values u, v = +-r included)
an option whose tilt interval and e-box contain the configuration is built, and at every grid phase
(and at random rational phases) it checks in Fractions:
  (1) the option is valid (validity never discards a real pinned configuration);
  (2) inside() => the point truly lies in the open square;
  (3) ex_lb <= the true number of lattice points of zeta + sZ^2 in int T;
  (4) side(kind) => a true point exists in that canonical column / row;  reach => true count >= 1;
  (5) FREE: true count == 0  <=>  e_rel in F_t (e_rel = kappa + e - zeta), for zeta in cl(I^2);
  (6) SIDE (lemma level): u_rel > r => a true point in canonical column 1, etc.
Expected output ends with XC_SELFTEST PASS."""
from fractions import Fraction as Fr
import random, sys
import xc_cert as X
from xc_trig import s, d, h, rot

random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
ntrial = int(sys.argv[2]) if len(sys.argv) > 2 else 20
X.set_grid(sys.argv[3] if len(sys.argv) > 3 else 'A')
HALF = Fr(1, 2)
bad = 0; nside = 0; nreach = 0; nin = 0; nfree = 0

def true_points(cx, cy, n1, n2, a, b):
    pts = set()
    for M in range(-1, 3):
        for N in range(-1, 3):
            px = a + M * s - cx; py = b + N * s - cy
            if abs(px * n1[0] + py * n1[1]) < HALF and abs(px * n2[0] + py * n2[1]) < HALF:
                pts.add((M, N))
    return pts

for trial in range(ntrial):
    tau = Fr(random.randint(80, 1500), 10000)
    c, sn = rot(tau); w = c + sn; r = (s * w - 1) / 2
    if r < 0:
        continue
    sg = random.choice((1, -1)); ci = random.randrange(4)
    n1 = (c, sg * sn); n2 = (-sg * sn, c)
    mode = random.random()
    if mode < 0.3:
        u = random.choice((r, -r)); v = r * Fr(random.randint(-1000, 1000), 1000)
    elif mode < 0.45:
        u = random.choice((r, -r)); v = random.choice((r, -r))
    else:
        u = r * Fr(random.randint(-1000, 1000), 1000); v = r * Fr(random.randint(-1000, 1000), 1000)
    ex = u * n1[0] + v * n2[0]; ey = u * n1[1] + v * n2[1]
    kx, ky = X.CORNERS[ci]; cx = kx + s / 2 + ex; cy = ky + s / 2 + ey
    dt = Fr(random.randint(1, 60), 100000); de = Fr(random.randint(1, 300), 100000)
    T = X.TiltD(max(Fr(0), tau - dt), tau + dt)
    o = X.Opt(T, sg, ci, (ex - de, ex + de, ey - de, ey + de))
    if not o.valid:
        bad += 1; print('VALIDITY violation', trial, float(tau), sg, ci); continue
    o.build()
    phases = [(ia, ib, X.PH[ia], X.PH[ib]) for ia in range(X.NQ) for ib in range(X.NQ)]
    for (ia, ib, a, b) in phases:
        pts = true_points(cx, cy, n1, n2, a, b)
        for M in (0, 1):
            for N in (0, 1):
                if o.ex_in(ia, ib, M, N):
                    nin += 1
                    if (M, N) not in pts:
                        bad += 1; print('inside violation', trial, ia, ib, M, N)
        if o.ex_lb(ia, ib) > len(pts):
            bad += 1; print('LB violation', trial, ia, ib)
        for kind in ('c1', 'c0', 'r1', 'r0'):
            if o.ex_side(ia, ib, kind):
                nside += 1
                m = int(kind[1])
                if not any((p[0] if kind[0] == 'c' else p[1]) == m for p in pts):
                    bad += 1; print('side violation', trial, ia, ib, kind)
        if o.reach(a, b):
            nreach += 1
            if not pts:
                bad += 1; print('reach violation', trial, ia, ib)
        # FREE and SIDE at lemma level with the exact configuration
        px = kx + ex - a; py = ky + ey - b
        uu = px * n1[0] + py * n1[1]; vv = px * n2[0] + py * n2[1]
        infree = abs(uu) <= r and abs(vv) <= r
        if infree != (len(pts) == 0):
            bad += 1; print('FREE violation', trial, ia, ib, float(uu), float(vv), float(r), pts)
        nfree += infree
        cols = {p[0] for p in pts}; rows = {p[1] for p in pts}
        if (uu > r and 1 not in cols) or (uu < -r and 0 not in cols) or (vv > r and 1 not in rows) or (vv < -r and 0 not in rows):
            bad += 1; print('SIDE violation', trial, ia, ib)
    # corners of cl(I^2) and random rational phases in cl(I^2): FREE
    for _ in range(200):
        a = d + h * Fr(random.randint(0, 4000), 4000); b = d + h * Fr(random.randint(0, 4000), 4000)
        pts = true_points(cx, cy, n1, n2, a, b)
        px = kx + ex - a; py = ky + ey - b
        uu = px * n1[0] + py * n1[1]; vv = px * n2[0] + py * n2[1]
        if (abs(uu) <= r and abs(vv) <= r) != (len(pts) == 0):
            bad += 1; print('FREE violation (random phase)', trial)
    print('trial', trial, 'tilt~%.2f' % (2 * 57.2957795 * float(tau)), 'sign', sg, 'corner', ci, 'u/r=%.3f v/r=%.3f' % (float(u / r) if r else 0, float(v / r) if r else 0), flush=True)
print('inside checks', nin, 'side attributions', nside, 'reach', nreach, 'free phases', nfree)
assert bad == 0, bad
print('XC_SELFTEST PASS')
