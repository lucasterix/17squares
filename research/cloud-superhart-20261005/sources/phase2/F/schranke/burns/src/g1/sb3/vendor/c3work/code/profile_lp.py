"""Class-profile LP (numerical, angle grid) for D4-invariant classes.
Each class: centre box (one representative piece; D4-invariance of weights makes it
sufficient) + tilt grid in [0,45deg].  Class 0 maximised.
Usage: python3 profile_lp.py SPEC.json  (list of classes with n, box, tilt range)"""
import sys, json, time, numpy as np
from kopt import scaled_system
from capclass_lp import CapClassLP, seed
L = 4.675530093604551

def run(spec, verbose=False, nth_per_deg=2):
    classes = []
    for c in spec:
        t0, t1 = c.get('tilt', [0, 45])
        n = max(3, int((t1 - t0) * nth_per_deg) + 1)
        classes.append(dict(n=c['n'], thetas=np.radians(np.linspace(t0, t1, n)), box=tuple(c['box'])))
    osys, orbs = scaled_system(L)
    lp = CapClassLP(osys, L, classes, [])
    seed(lp, L)
    M = lp.loop(price_on=False, verbose=verbose, every=10)
    return M, lp

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    t0 = time.time()
    M, lp = run(spec)
    need = spec[0]['n']
    print('RESULT', sys.argv[1], 'max class0 mass %.6f need %d margin %+.6f G %s time %.0f' % (M, need, M - need, np.round(lp.G, 4), time.time() - t0), flush=True)
    import pickle
    pickle.dump({'spec': spec, 'M': M, 'w': lp.w, 'G': lp.G, 'P': lp.P, 'PC': lp.PC, 'mu': lp.mu}, open(sys.argv[1].replace('.json', '.pkl'), 'wb'))
