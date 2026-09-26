"""Per-direction loss rates and windows of the M2 word bounds with independent angles (FLOAT).
Modes:
  hfix : h-word (K1-K7, cells on), common block angle fixed at b_M2, one square deviated: M = G_h(b_M2; delta_q)
  h36  : same at the h-word's weakest block angle b = 36.5746 deg (margin 1.27e-4)
  full : full word (K1-K7, P1-P9, cells on), a4, a7 at M2 values, one square deviated, M = min over b in b_M2 +- 1.5 deg
  hb   : h-word with b free in [b_M2 - 0.25, b_M2 + 1.5] deg (what the chain alone gives near M2 if b is only known to
         lie in that interval)
rate = (M(0) - M(t))/t, window = largest t (bisection) with M(t) >= U.
Output runs/m2_scan_<mode>.json."""
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize_scalar
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from m2word import *

MODE = sys.argv[1] if len(sys.argv) > 1 else 'hfix'
t_cpu0 = time.process_time()
BH = 36.5746307964 * D2R
FULL = LINKS_H + LINKS_P


def M(dev):
    if MODE == 'hfix':
        return G(m2_angles(BM2, dev=dev), LINKS_H, SQ_H)
    if MODE == 'h36':
        return G(m2_angles(BH, dev=dev), LINKS_H, SQ_H)
    if MODE == 'hb':
        lo, hi = BM2 - 0.25 * D2R, BM2 + 1.5 * D2R
        f = lambda b: G(m2_angles(b, dev=dev), LINKS_H, SQ_H)
        bs = np.linspace(lo, hi, 8)
        vals = [f(b) for b in bs]
        k = int(np.argmin(vals))
        r = minimize_scalar(f, bounds=(bs[max(k - 1, 0)], bs[min(k + 1, 7)]), method='bounded', options=dict(xatol=1e-9))
        return min(r.fun, vals[k])
    # full
    f = lambda b: G(m2_angles(b, dev=dev), FULL, SQ_F)
    bs = BM2 + np.linspace(-1.5, 1.5, 13) * D2R
    vals = [f(b) for b in bs]
    k = int(np.argmin(vals))
    r = minimize_scalar(f, bounds=(bs[max(k - 1, 0)], bs[min(k + 1, 12)]), method='bounded', options=dict(xatol=1e-9))
    return min(r.fun, vals[k])


squares = SQ_H if MODE in ('hfix', 'h36', 'hb') else SQ_F
M0 = M({})
print('mode %s: M(0) = %.12f  (M0 - U = %.3e)' % (MODE, M0, M0 - U), flush=True)
out = dict(mode=MODE, M0=M0, dirs={})
for q in squares:
    for sg in (+1, -1):
        res = {}
        for t in (1e-5, 1e-4, 1e-3):
            res['rate_%g' % t] = (M0 - M({q: sg * t})) / t
        lo, hi = 0.0, 0.2
        if M({q: sg * hi}) >= U:
            W = hi; flag = '>=0.2rad'
        else:
            for it in range(16):
                mid = 0.5 * (lo + hi)
                if M({q: sg * mid}) >= U: lo = mid
                else: hi = mid
            W = lo; flag = ''
        res.update(window_rad=W, window_deg=W / D2R, flag=flag)
        out['dirs']['%d%s' % (q, '+' if sg > 0 else '-')] = res
        print('sq %2d %s: rate(1e-5)=%+.4f rate(1e-4)=%+.4f rate(1e-3)=%+.4f /rad  window=%.4f deg %s' %
              (q, '+' if sg > 0 else '-', res['rate_1e-05'], res['rate_0.0001'], res['rate_0.001'], res['window_deg'], flag), flush=True)
out['cpu_s'] = time.process_time() - t_cpu0
json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/runs/m2_scan_%s.json' % MODE, 'w'), indent=1)
print('cpu %.1f s' % out['cpu_s'])
