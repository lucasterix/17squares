"""adversarial test of the universal tree bound on E1's word type WITHOUT (F),(B): all 17 angles free,
relation spec = E1's (one face per pair; E-E pairs: both choices sampled).  Minimise AC(alpha) - U and compare with
LP(alpha) (fixed-angle LP of the same spec = best stress certificate; >= U within LOCAL-E1 by the local theorem).
Output JSON lines: directional scans and Nelder-Mead minima."""
import sys, json, math, random
import numpy as np
from scipy.optimize import minimize
from typelevel import spec_alts, lp_ac
from data import load_e1, U

P0, _ = load_e1()
ang0 = P0[:, 2].copy()
alts = spec_alts(P0)
rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 5)


def spec_choice(mode):
    if mode == 'first':
        return [(i, j, *fl[0], g) for (i, j, fl, g) in alts]
    if mode == 'last':
        return [(i, j, *fl[-1], g) for (i, j, fl, g) in alts]
    return [(i, j, *rng.choice(fl), g) for (i, j, fl, g) in alts]


def acv(d_deg, spec):
    lp, ac = lp_ac(ang0 + np.radians(d_deg), spec)
    return lp, ac


# (a) coordinate directions and the collective block rotation (+7 following), both signs
for mode in ('first', 'last'):
    spec = spec_choice(mode)
    for k in list(range(17)) + ['block', 'block+7']:
        for sgn in (1, -1):
            for step in (0.05, 0.3, 1.0):
                d = np.zeros(17)
                if k == 'block':
                    d[[0, 3, 4, 5, 8, 13]] = sgn * step
                elif k == 'block+7':
                    d[[0, 3, 4, 5, 8, 13]] = sgn * step; d[7] = sgn * step * 0.19
                else:
                    d[k] = sgn * step
                lp, ac = acv(d, spec)
                print(json.dumps({'kind': 'coord', 'spec': mode, 'k': k, 'dir': sgn * step, 'lp_minus_U': lp - U,
                                  'ac_minus_U': ac - U}), flush=True)
# (b) random directions
for t in range(150):
    spec = spec_choice('rand')
    v = np.array([rng.gauss(0, 1) for _ in range(17)]); v /= np.linalg.norm(v)
    for step in (0.1, 0.5):
        lp, ac = acv(v * step, spec)
        print(json.dumps({'kind': 'randdir', 't': t, 'step': step, 'lp_minus_U': lp - U, 'ac_minus_U': ac - U}), flush=True)
# (c) Nelder-Mead minimisation of AC within the cube |d_i| <= R (penalty outside)
for t in range(12):
    spec = spec_choice('rand')
    R = 2.0
    x0 = np.array([rng.uniform(-0.5, 0.5) for _ in range(17)])

    def obj(d):
        pen = 1e3 * np.sum(np.maximum(np.abs(d) - R, 0))
        return acv(d, spec)[1] - U + pen
    res = minimize(obj, x0, method='Nelder-Mead', options={'maxfev': 1500, 'xatol': 1e-4, 'fatol': 1e-10})
    lp, ac = acv(res.x, spec)
    print(json.dumps({'kind': 'nm', 't': t, 'ac_min_minus_U': ac - U, 'lp_at_min_minus_U': lp - U,
                      'max_abs_d_deg': float(np.max(np.abs(res.x))), 'nfev': int(res.nfev)}), flush=True)
