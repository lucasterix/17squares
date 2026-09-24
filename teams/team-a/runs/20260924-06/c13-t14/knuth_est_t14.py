"""knuth_est_t14.py -- DISCOVERY ONLY (not evidence): Knuth's random-probe estimate of the size of the
p3fold_ck search tree of one root of a box (same refute/split as the certifier, imported from the hash-pinned
cert/p3fold_ck.py; ranked mode for non-symmetric boxes).  Used only for the cost estimate of the uncertified
remainder.  The estimate is unbiased for the tree size but has a heavy right tail; it is reported with its
spread and is never used to claim coverage.
usage: python3 knuth_est_t14.py BOX ROOT NPROBE SEED"""
import os, sys, random, time, statistics
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cert'))
from fractions import Fraction as Fr                       # noqa: E402
import p3fold_ck as P                                       # noqa: E402
from c13r2_kernel import Tilt                               # noqa: E402

box = sys.argv[1]; ri = int(sys.argv[2]); nprobe = int(sys.argv[3]); random.seed(int(sys.argv[4]))
tl = []
for p in box.split(','):
    a, b = (Fr(x) for x in p.split(':'))
    lo, _ = P.tan_half_bounds_fast(a); _, hi = P.tan_half_bounds_fast(b)
    tl.append(Tilt(lo, hi))
C = P.Cert(9, Fr(1, 16000), adaptive=True)
C.ranked = not all(T.tau0 == tl[0].tau0 and T.tau1 == tl[0].tau1 for T in tl)
r = P.roots(tl)[ri]
order = sorted(range(4), key=lambda j: P.CYCLE.index(r[j].ci))
ests = []; t0 = time.time(); leaves = 0
for k in range(nprobe):
    nd, XS, YS = r, P.ALLX, P.ALLX; w = 1; est = 0
    while True:
        est += w
        ok, XS, YS = C.refute(nd, XS, YS)
        if ok:
            break
        ch = C.split(nd, order)
        if ch is None:
            leaves += 1
            break
        w *= len(ch); nd = random.choice(ch)
    ests.append(est)
m = statistics.mean(ests)
se = statistics.stdev(ests) / len(ests) ** 0.5 if len(ests) > 1 else float('nan')
print('KNUTH', box, 'root', ri, 'probes', nprobe, 'mean %.4g' % m, 'se %.3g' % se,
      'median %.3g' % statistics.median(ests), 'max %.3g' % max(ests), 'probe-leaves', leaves,
      '%.0fs' % (time.time() - t0), flush=True)
