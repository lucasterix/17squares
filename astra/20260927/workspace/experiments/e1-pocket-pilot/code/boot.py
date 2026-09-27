"""Bootstrap driver: design lam for all (coordinate, sign, branch) on one box, then rounds of rigorous evaluation."""
import sys, json, time, pickle
from fractions import Fraction as F
import numpy as np
import loc, word
from testloc import mkbox, refvec
def container_W(ref):
    W = [F(0)]*loc.NV
    for j in range(loc.NV - 1):
        W[j] = max(ref[j] - F(1, 2), loc.ULOC_Q - F(1, 2) - ref[j])
    return W
def design_all(lo, hi, Wdes, ref, brs):
    certs = {}
    for br in brs:
        bkey = '%d%d' % (br['b313'], br['b48'])
        for q in loc.SQ:
            for c in 'xy':
                j = loc.VI[(q, c)]
                for s in (1, -1):
                    val, lam = loc.design(br, lo, hi, (j, s), np.array([float(v) for v in Wdes]), np.array([float(v) for v in ref]))
                    certs[(bkey, j, s)] = (val, lam)
    return certs
def rounds(lo, hi, certs, ref, W0, nr=8, log=None):
    W = list(W0); hist = []
    brs = {k[0] for k in certs}
    for r in range(nr):
        newW = [F(0)]*loc.NV
        worst = {}
        for (bkey, j, s), (val, lam) in certs.items():
            br = {'b313': int(bkey[0]), 'b48': int(bkey[1])}
            if lam is None:
                b = None
            else:
                b, info = loc.rig_bound(br, lo, hi, (j, s), lam, W, ref)
            bq = F(1000) if b is None else F(float(b.upper().mid())) + F(1, 10**12)  # outward: upper() then +1e-12
            worst[(j, s)] = max(worst.get((j, s), F(-1000)), bq)
        for j in range(loc.NV - 1):
            newW[j] = min(W[j], max(worst[(j, 1)], worst[(j, -1)]))
        core = max(newW[loc.VI[(q, c)]] for q in loc.CORE for c in 'xy')
        sl = {('%s%d' % (c, q)): round(float(newW[loc.VI[(q, c)]]), 4) for q in (2, 4, 13) for c in 'xy'}
        msg = 'round %d max core W %.5f sliders %s' % (r, float(core), sl)
        print(msg, flush=True)
        if log: log.write(msg + '\n'); log.flush()
        hist.append([float(v) for v in newW])
        if newW == W: break
        W = newW
    return W, hist
if __name__ == '__main__':
    a = F(sys.argv[1]); w = F(sys.argv[2]); tag = sys.argv[3]
    lo, hi = mkbox(a, a, w)
    ref = refvec()
    Wdes = [F(3, 100)]*loc.NV
    for (q, c), v in {(2, 'x'): F(52, 100), (4, 'x'): F(34, 100), (4, 'y'): F(40, 100), (13, 'x'): F(34, 100), (13, 'y'): F(40, 100)}.items():
        Wdes[loc.VI[(q, c)]] = v
    Wdes[loc.IL] = F(0)
    brs = word.branches(('b313', 'b48'))
    t0 = time.time()
    certs = design_all(lo, hi, Wdes, ref, brs)
    print('designed', len(certs), 'in %.0f s' % (time.time() - t0), flush=True)
    pickle.dump(dict(lo=lo, hi=hi, ref=ref, certs=certs), open('../data/boot_%s.pkl' % tag, 'wb'))
    W0 = container_W(ref)
    W, hist = rounds(lo, hi, certs, ref, W0, nr=12)
    json.dump(dict(a=str(a), w=str(w), W=[str(v) for v in W], hist=hist), open('../data/boot_%s.json' % tag, 'w'))
    print('done %.0f s' % (time.time() - t0))
