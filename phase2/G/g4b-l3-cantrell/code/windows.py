"""Per-direction loss rates and windows (FLOAT) for the pocket sub-words and the full words of Cantrell and L3.
M(dev) = min over the common (group) angles of G(angles + dev), G = min over branches of the word LP (cells on).
Rate = (M(+-t) - M(0))/t per rad at t = 0.25 deg; window W = sup{t : M(+-t) >= U} (bisection, cap 20 deg)."""
import sys, math, json, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from closed import *
import numpy as np
from scipy.optimize import minimize


class Case:
    def __init__(self, name, W, keep, angfun, p0, squares, lo=0.0, hi=85.0):
        self.name, self.W, self.angfun, self.p0, self.squares = name, W, angfun, list(p0), squares
        self.drop = [] if keep is None else sub(W, keep)
        self.lo, self.hi = lo, hi
        self.best_p = list(p0)

    def G(self, p, dev):
        lo = self.lo if isinstance(self.lo, tuple) else (self.lo, self.lo)
        hi = self.hi if isinstance(self.hi, tuple) else (self.hi, self.hi)
        if p[0] < lo[0] or p[1] < lo[1] or p[0] > hi[0] or p[1] > hi[1]:
            return 1e3
        return self.W.G(self.angfun(p, dev), drop=self.drop)

    def Gmin(self, dev, extra_starts=()):
        best = (math.inf, None)
        for s in [self.p0, self.best_p] + list(extra_starts):
            r = minimize(lambda p: self.G(p, dev), s, method='Nelder-Mead',
                         options=dict(xatol=1e-7, fatol=1e-12, maxiter=600, initial_simplex=None))
            if r.fun < best[0]:
                best = (r.fun, list(r.x))
        return best


def c_ang(p, dev):
    return c_angles(p[0], p[1], dev=dev)


def l3_ang(p, dev):
    return l3_angles(p[0], p[1], dev=dev)


CASES = {
    # common-angle domains: the word LP's nearest-normal representation is faithful only within 45 deg of the nominal
    # directions: tilts in [5, 80] (Cantrell), theta in [5, 85], gamma in [0, 80] (L3)
    'C-arch': lambda: Case('C-arch', C_WORD, C_ARCH, c_ang, (32.935, 32.935), [9, 3, 13, 15, 1, 16, 14, 4, 10], (5.0, 5.0), (80.0, 80.0)),
    'C-full': lambda: Case('C-full', C_WORD, None, c_ang, (C_TAU, C_TAU_L), [9, 3, 13, 15, 1, 16, 14, 4, 10, 2, 7, 8, 11, 12], (5.0, 5.0), (80.0, 80.0)),
    'L3-H': lambda: Case('L3-H', L3_WORD, L3_H, l3_ang, (49.040, 34.122), [0, 1, 2, 3, 4, 6, 8, 11, 13, 14, 16], (5.0, 0.0), (85.0, 80.0)),
    'L3-full': lambda: Case('L3-full', L3_WORD, L3_FULL, l3_ang, (L3_TH, L3_GA), [0, 1, 2, 3, 4, 6, 7, 8, 10, 11, 13, 14, 15, 16], (5.0, 0.0), (85.0, 80.0)),
}


def window(case, q, sgn, M0, tmax=20.0, it=11):
    lo, hi = 0.0, tmax
    v = case.Gmin({q: sgn * hi})[0]
    if v >= U:
        return tmax, v
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        v = case.Gmin({q: sgn * mid})[0]
        if v >= U:
            lo = mid
        else:
            hi = mid
    return lo, None


if __name__ == "__main__":
    which = sys.argv[1:] or list(CASES)
    res = {}
    for nm in which:
        t0 = time.time()
        case = CASES[nm]()
        M0, p0 = case.Gmin({})
        case.best_p = p0
        print('== %s: M0 = %.10f at %s  (M0-U = %.3e)' % (nm, M0, ['%.4f' % x for x in p0], M0 - U), flush=True)
        rows = []
        for q in case.squares:
            rr = []
            for sgn in (1, -1):
                t = 0.25
                Mt = case.Gmin({q: sgn * t})[0]
                rate = (Mt - M0) / (t * D2R)
                w, _ = window(case, q, sgn, M0)
                rr.append((rate, w))
            rows.append((q, rr))
            print('  sq%-2d  rate+ %+8.4f /rad  W+ %7.3f deg | rate- %+8.4f /rad  W- %7.3f deg' % (q, rr[0][0], rr[0][1], rr[1][0], rr[1][1]), flush=True)
        res[nm] = dict(M0=M0, p0=p0, rows=rows, secs=time.time() - t0)
        print('   (%.0fs)' % (time.time() - t0), flush=True)
        json.dump(res, open(DIR + '/runs/windows_%s.json' % '_'.join(which), 'w'), indent=1)
