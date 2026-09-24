"""xc_selftest2.py -- LARGE-node soundness self-test of the auditor's certifier predicates (xc_cert.py).
xc_selftest.py uses tiny nodes around a configuration; here the node is drawn first, with widths as they
occur in the search (tau intervals up to the whole root interval, e-boxes up to the whole [-R,R]^2 root
box), and then many exact configurations INSIDE the node are sampled (tau uniform in [tau0,tau1],
e uniform in E cap F_t by rejection).  For each configuration and every grid phase (both grids) it checks:
  inside() => truly inside;  ex_lb <= true count;  side(kind) => true point in that column/row;
  reach => true count >= 1;  validity => the configuration (which has e in F_t, so kappa is free) is
  never declared invalid;  and, via the site filter, the configuration's own container sites survive.
Expected output ends with XC_SELFTEST2 PASS."""
from fractions import Fraction as Fr
import random, sys
import xc_cert as X
from xc_trig import s, d, h, V, rot, tau_lower, tau_upper

random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
nnode = int(sys.argv[2]) if len(sys.argv) > 2 else 20
ncfg = int(sys.argv[3]) if len(sys.argv) > 3 else 6
tmaxdeg = Fr(sys.argv[4]) if len(sys.argv) > 4 else Fr(12)
HALF = Fr(1, 2)
TLO, THI = tau_lower(Fr(9, 10)), tau_upper(tmaxdeg)
Rroot = X.TiltD(TLO, THI).Rp
bad = 0; cnt = dict(inside=0, side=0, reach=0, cfg=0, invalid_nodes=0)

def rnd(a, b):
    return a + (b - a) * Fr(random.randint(0, 10 ** 6), 10 ** 6)

for gname in ('A', 'P'):
    X.set_grid(gname)
    for nn in range(nnode):
        # random node: tau interval [t0,t1] inside [TLO,THI] of random dyadic-ish width, e-box inside [-R,R]^2
        k = random.randint(0, 9)
        w = (THI - TLO) / 2 ** k
        t0 = rnd(TLO, THI - w); t1 = t0 + w
        T = X.TiltD(t0, t1)
        kk = random.randint(0, 6); ew = 2 * Rroot / 2 ** kk
        ex0 = rnd(-Rroot, Rroot - ew); ey0 = rnd(-Rroot, Rroot - ew)
        kk2 = random.randint(0, 6); ew2 = 2 * Rroot / 2 ** kk2
        ey0 = rnd(-Rroot, Rroot - ew2)
        E = (ex0, ex0 + ew, ey0, ey0 + ew2)
        sg = random.choice((1, -1)); ci = random.randrange(4)
        o = X.Opt(T, sg, ci, E)
        o.build()
        kx, ky = X.CORNERS[ci]
        got = 0; tries = 0
        while got < ncfg and tries < 400:
            tries += 1
            tau = rnd(t0, t1); c, sn = rot(tau); r = (s * (c + sn) - 1) / 2
            if r < 0:
                continue
            n1 = (c, sg * sn); n2 = (-sg * sn, c)
            ex = rnd(E[0], E[1]); ey = rnd(E[2], E[3])
            u = ex * n1[0] + ey * n1[1]; v = ex * n2[0] + ey * n2[1]
            if abs(u) > r or abs(v) > r:
                continue                       # e must lie in F_t (Lemma PIN)
            got += 1; cnt['cfg'] += 1
            if not o.valid:
                # allowed only if the container excludes every site of this configuration
                wt = c + sn
                xs = [i for i in range(-3, 6) if wt / 2 <= kx + s / 2 + ex + i * s <= V - wt / 2]
                ys = [i for i in range(-3, 6) if wt / 2 <= ky + s / 2 + ey + i * s <= V - wt / 2]
                if xs and ys:
                    bad += 1; print('VALIDITY violation', gname, nn, float(tau), float(ex), float(ey))
                continue
            cx = kx + s / 2 + ex; cy = ky + s / 2 + ey
            for ia in range(X.NQ):
                for ib in range(X.NQ):
                    a, b = X.PH[ia], X.PH[ib]
                    pts = set()
                    for M in range(-1, 3):
                        for N in range(-1, 3):
                            px = a + M * s - cx; py = b + N * s - cy
                            if abs(px * n1[0] + py * n1[1]) < HALF and abs(px * n2[0] + py * n2[1]) < HALF:
                                pts.add((M, N))
                    for M in (0, 1):
                        for N in (0, 1):
                            if o.ex_in(ia, ib, M, N):
                                cnt['inside'] += 1
                                if (M, N) not in pts:
                                    bad += 1; print('inside violation', gname, nn, ia, ib, M, N)
                    if o.ex_lb(ia, ib) > len(pts):
                        bad += 1; print('LB violation', gname, nn, ia, ib)
                    for kind in ('c1', 'c0', 'r1', 'r0'):
                        if o.ex_side(ia, ib, kind):
                            cnt['side'] += 1
                            m = int(kind[1])
                            if not any((p[0] if kind[0] == 'c' else p[1]) == m for p in pts):
                                bad += 1; print('side violation', gname, nn, ia, ib, kind)
                    if o.reach(a, b):
                        cnt['reach'] += 1
                        if not pts:
                            bad += 1; print('reach violation', gname, nn, ia, ib)
        print('grid', gname, 'node', nn, 'tau-width 2^-%d' % k, 'e-widths 2^-%d,2^-%d of 2R' % (kk, kk2),
              'valid', o.valid, 'configs', got, flush=True)
print(cnt)
assert bad == 0, bad
print('XC_SELFTEST2 PASS')
