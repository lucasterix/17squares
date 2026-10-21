"""selftest_pf.py -- soundness self-test of the p3fold lower bounds (exact; not part of the proof).
For random exact configurations (rational tau = tan(t/2), rational offset e = u n1 + v n2 in F_t, sign,
corner) it builds a p3fold option whose tilt interval and e-box CONTAIN the configuration and checks, in
Fractions, at all 784 sample phases:
  (1) the option is valid (the certificate never discards a real configuration by test V1);
  (2) the P3 lower bound lb(idx) <= the true number of lattice points in the open square;
  (3) every attributed cell (M,N) proposed by the float masks and confirmed by verify_cell is truly
      inside the open square;
  (4) every exact side attribution (Lemma SIDE: some point in canonical column / row m) is true.
Also a mutation check: with the P3 budget raised (refute only at >= 5) the certificate must leave
leaves on a small box (run separately: see REPORT).  Expected output ends with 'SELFTEST_PF PASS'."""
from fractions import Fraction as Fr
import random, sys
from c13r2_kernel import s, d, h, Tilt, rot
from p3cert2 import CORNERS, PHASES
import p3fold
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
ntrial = int(sys.argv[2]) if len(sys.argv) > 2 else 12
bad = 0; nside = 0
for trial in range(ntrial):
    tau = Fr(random.randint(90, 1500), 10000)                  # tilts ~1 .. 17 deg
    c, sn = rot(tau); w = c + sn; r = (s * w - 1) / 2
    if r <= 0:
        continue
    sg = random.choice((1, -1)); ci = random.randrange(4)
    n1 = (c, sg * sn); n2 = (-sg * sn, c)
    u = r * Fr(random.randint(-1000, 1000), 1000); v = r * Fr(random.randint(-1000, 1000), 1000)
    ex = u * n1[0] + v * n2[0]; ey = u * n1[1] + v * n2[1]
    kx, ky = CORNERS[ci]; cx = kx + s / 2 + ex; cy = ky + s / 2 + ey
    dt = Fr(random.randint(1, 40), 100000); de = Fr(random.randint(1, 200), 100000)
    T = Tilt(max(Fr(0), tau - dt), tau + dt)
    o = p3fold.Opt(T, sg, ci, (ex - de, ex + de, ey - de, ey + de))
    assert o.valid, ('valid', trial)
    o.build_masks()
    for idx, (a, b) in enumerate(PHASES):
        true_pts = set()
        for m in range(-1, 3):
            for n in range(-1, 3):
                px = a + m * s - cx; py = b + n * s - cy
                if abs(px * n1[0] + py * n1[1]) < Fr(1, 2) and abs(px * n2[0] + py * n2[1]) < Fr(1, 2):
                    true_pts.add((m, n))
        if o.lb(idx) > len(true_pts):
            bad += 1; print('LB violation', trial, idx)
        for (m, n) in o.cells.get(idx, ()):
            if o.verify_cell(idx, m, n) and (m, n) not in true_pts:
                bad += 1; print('cell violation', trial, idx, m, n)
        for kind in ('c', 'r'):
            for m in (0, 1):
                if o.side_exact(idx, kind, m):
                    nside += 1
                    if not any((p[0] if kind == 'c' else p[1]) == m for p in true_pts):
                        bad += 1; print('side violation', trial, idx, kind, m)
    print('trial', trial, 'tilt~%.2f' % float(2 * 57.29578 * float(tau)), 'sign', sg, 'corner', ci, 'ok', flush=True)
assert bad == 0
print('side attributions checked:', nside)
print('SELFTEST_PF PASS')
