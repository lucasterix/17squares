"""Per-direction loss rates and windows of the Burns word bound with independent angles (FLOAT).
M(q, sigma, t) = min_b G(b, delta_q = sigma*t): G = min over branches of the word LP (cells on/off).
Outputs runs/scan_dirs_<mode>.json."""
import sys, json, math, time
import numpy as np
from scipy.optimize import minimize_scalar
sys.path.insert(0, '.')
from word import *

MODE = sys.argv[1] if len(sys.argv) > 1 else 'cells'
CELLS = (MODE == 'cells')
t_cpu0 = time.process_time()


def min_over_b(dev, lo=-3.0, hi=3.0, n=25):
    bs = BB + np.linspace(lo, hi, n)*D2R
    vals = [G(burns_angles(b, dev), cells=CELLS) for b in bs]
    k = int(np.argmin(vals))
    a, c = bs[max(k-1, 0)], bs[min(k+1, n-1)]
    r = minimize_scalar(lambda b: G(burns_angles(b, dev), cells=CELLS), bounds=(a, c), method='bounded',
                        options=dict(xatol=1e-10))
    if r.fun < vals[k]:
        return r.fun, r.x
    return vals[k], bs[k]


if __name__ == "__main__":
    # slopes of f and h at bB
    e = 1e-6
    fp = (f_chain(BB+e) - f_chain(BB-e))/(2*e); hp = (h_pocket(BB+e) - h_pocket(BB-e))/(2*e)
    lam_f = -hp/(fp - hp); lam_h = fp/(fp - hp)
    print("f'(bB)=%.6f /rad  h'(bB)=%.6f /rad  -> weights lam_f=%.4f lam_h=%.4f" % (fp, hp, lam_f, lam_h))
    m0, b0 = min_over_b({})
    print("check min_b at zero deviation: %.12f at b=%.8f deg (LB=%.12f)" % (m0, b0/D2R, LB))
    out = dict(mode=MODE, fprime=fp, hprime=hp, lam_f=lam_f, lam_h=lam_h, dirs={})
    for q in BLOCK + FRAME:
        for sg in (+1, -1):
            res = {}
            for t in (1e-5, 1e-4, 1e-3):
                m, b = min_over_b({q: sg*t})
                res['rate_%g' % t] = (LB - m)/t
            # window by bisection on t in [0, tmax]
            lo, hi = 0.0, 0.2
            mhi, _ = min_over_b({q: sg*hi})
            if mhi >= U:
                W = hi; flag = '>=0.2rad'
            else:
                for it in range(22):
                    mid = 0.5*(lo + hi)
                    m, _ = min_over_b({q: sg*mid})
                    if m >= U: lo = mid
                    else: hi = mid
                W = lo; flag = ''
            res['window_rad'] = W; res['window_deg'] = W/D2R; res['flag'] = flag
            # worst-case rate on [0, W]: (LB - M(t))/t sampled
            ts = np.linspace(W/8, W, 8) if W > 0 else []
            wr = 0.0
            for t in ts:
                m, _ = min_over_b({q: sg*t})
                wr = max(wr, (LB - m)/t)
            res['worst_rate_on_window'] = wr
            out['dirs']['%d%s' % (q, '+' if sg > 0 else '-')] = res
            print("sq %2d %s: rate(1e-5)=%+.4f rate(1e-4)=%+.4f rate(1e-3)=%+.4f /rad  window=%.5f deg %s worst rate=%.4f" %
                  (q, '+' if sg > 0 else '-', res['rate_1e-05'], res['rate_0.0001'], res['rate_0.001'],
                   res['window_deg'], flag, wr), flush=True)
    out['cpu_s'] = time.process_time() - t_cpu0
    json.dump(out, open('../runs/scan_dirs_%s.json' % MODE, 'w'), indent=1)
    print("cpu %.1f s" % out['cpu_s'])
