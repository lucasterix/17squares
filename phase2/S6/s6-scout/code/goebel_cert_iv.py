"""Second, independent checker for the strict Goebel lemma (different library and different subdivision):
mpmath.iv interval arithmetic (outward rounding), octree subdivision (every unresolved box is split into 8),
closure tests written independently:
  (A') containment impossible: the lower end of x - h(t) is ... we use: x_hi - hmin < 0 or (s - x_lo) - hmin < 0 (same y),
       hmin = min(h(t0), h(t1)) evaluated with iv (h concave on [0,pi/2]);
  (B') some point P with |cos t (Px-x) + sin t (Py-y)| < 1/2 and |-sin t (Px-x) + cos t (Py-y)| < 1/2 on the whole box.
Usage: goebel_cert_iv.py s_num s_den eta_num eta_den [--dropP4]   exit 0 iff every box closed.
"""
import sys, time
from mpmath import iv, mpf, mp
iv.dps = 30
mp.dps = 30
a = [x for x in sys.argv[1:] if not x.startswith('--')]
s = iv.mpf(a[0]) / iv.mpf(a[1]) if len(a) >= 2 else iv.mpf(6689) / iv.mpf(2500)
eta = iv.mpf(a[2]) / iv.mpf(a[3]) if len(a) >= 4 else iv.mpf(1) / iv.mpf(100)
PTS = [(1 - eta, 1 - eta), (s - 1 + eta, 1 - eta), (1 - eta, s - 1 + eta), (s - 1 + eta, s - 1 + eta)]
if '--dropP4' in sys.argv:
    PTS = PTS[:3]
HALF = iv.mpf(1) / 2
PI2 = iv.pi / 2


def h(t):
    return (iv.cos(t) + iv.sin(t)) / 2


def closed(x0, x1, y0, y1, t0, t1):
    X = iv.mpf([x0, x1]); Y = iv.mpf([y0, y1]); T = iv.mpf([t0, t1])
    h0 = h(iv.mpf(t0)); h1 = h(iv.mpf(t1))
    hmin_lo = min(h0.a, h1.a)
    if x1 < hmin_lo or (s - iv.mpf(x0)).b < hmin_lo or y1 < hmin_lo or (s - iv.mpf(y0)).b < hmin_lo:
        return 'A'
    c = iv.cos(T); sn = iv.sin(T)
    for (px, py) in PTS:
        dx = px - X; dy = py - Y
        u = c * dx + sn * dy
        w = -sn * dx + c * dy
        if u.b < HALF.a and u.a > -HALF.a and w.b < HALF.a and w.a > -HALF.a:
            return 'B'
    return None


def main():
    t_start = time.process_time()
    lo, hi = mpf(1) / 2, (s.a - mpf(1) / 2)
    tmax = PI2.b
    stack = [(lo, hi, lo, hi, mpf(0), tmax, 0)]
    cnt = {'A': 0, 'B': 0}
    unres = 0; nodes = 0
    while stack:
        x0, x1, y0, y1, t0, t1, d = stack.pop()
        nodes += 1
        r = closed(x0, x1, y0, y1, t0, t1)
        if r:
            cnt[r] += 1
            continue
        if d >= 22:
            unres += 1
            if unres > 300:
                break
            continue
        xm = (x0 + x1) / 2; ym = (y0 + y1) / 2; tm = (t0 + t1) / 2
        for (a0, a1) in ((x0, xm), (xm, x1)):
            for (b0, b1) in ((y0, ym), (ym, y1)):
                for (c0, c1) in ((t0, tm), (tm, t1)):
                    stack.append((a0, a1, b0, b1, c0, c1, d + 1))
    print(dict(checker='mpmath.iv octree', s=str(s.mid), eta=str(eta.mid), npts=len(PTS), nodes=nodes,
               closed_A=cnt['A'], closed_B=cnt['B'], unresolved=unres, cpu_s=round(time.process_time() - t_start, 1)))
    sys.exit(0 if unres == 0 else 1)


if __name__ == '__main__':
    main()
