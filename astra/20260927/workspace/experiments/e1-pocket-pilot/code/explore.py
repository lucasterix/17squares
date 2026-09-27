"""Run design + bootstrap rounds on a list of boxes; per-branch emptiness handling.  Primary (arb) bounds."""
import sys, json, time
from fractions import Fraction as F
import numpy as np
import loc, word
from testloc import refvec
from boot import container_W
BRS = word.branches(('b313', 'b48'))
def box_at(dth, dp7, a_th, a_p7, w):
    """box with centre (theta0 + dth, phi7^0 + dp7) (degrees, rational offsets from dyadic E1 centre), half-widths."""
    cth = F(round(loc.TH0_DEG*2**24), 2**24) + dth
    cp7 = F(round(loc.P70_DEG*2**24), 2**24) + dp7
    lo, hi = {}, {}
    for k in loc.PARAMS:
        if k == 'th': lo[k], hi[k] = cth - a_th, cth + a_th
        elif k == 'p7': lo[k], hi[k] = cp7 - a_p7, cp7 + a_p7
        else: lo[k], hi[k] = -w, w
    return lo, hi
def Wdesign():
    Wd = [F(3, 100)]*loc.NV
    for (q, c), v in {(2, 'x'): F(52, 100), (4, 'x'): F(34, 100), (4, 'y'): F(40, 100), (13, 'x'): F(34, 100), (13, 'y'): F(40, 100)}.items():
        Wd[loc.VI[(q, c)]] = v
    Wd[loc.IL] = F(0)
    return Wd
def run_box(lo, hi, ref, Wd=None, nr=10):
    Wd = Wd or Wdesign()
    certs = {}
    for br in BRS:
        bk = '%d%d' % (br['b313'], br['b48'])
        for q in loc.SQ:
            for c in 'xy':
                j = loc.VI[(q, c)]
                for s in (1, -1):
                    val, lam = loc.design(br, lo, hi, (j, s), np.array([float(v) for v in Wd]), np.array([float(v) for v in ref]))
                    certs[(bk, j, s)] = lam
    W = container_W(ref); alive = {('%d%d' % (b['b313'], b['b48'])) for b in BRS}
    for r in range(nr):
        bnd = {}
        for (bk, j, s), lam in certs.items():
            if bk not in alive: continue
            br = {'b313': int(bk[0]), 'b48': int(bk[1])}
            if lam is None: bnd[(bk, j, s)] = F(1000); continue
            b, info = loc.rig_bound(br, lo, hi, (j, s), lam, W, ref)
            bnd[(bk, j, s)] = F(float(b.upper().mid())) + F(1, 10**12)
        for bk in list(alive):
            if any(bnd[(bk, j, 1)] + bnd[(bk, j, -1)] < 0 for j in range(loc.NV - 1)):
                alive.discard(bk)
        if not alive:
            return dict(empty=True, rounds=r + 1, W=None, certs=certs)
        newW = list(W)
        for j in range(loc.NV - 1):
            newW[j] = min(W[j], max(max(bnd[(bk, j, 1)], bnd[(bk, j, -1)]) for bk in alive))
        if newW == W: break
        W = newW
    core = max(W[loc.VI[(q, c)]] for q in loc.CORE for c in 'xy')
    return dict(empty=False, rounds=r + 1, W=W, core=core, alive=sorted(alive), certs=certs)
if __name__ == '__main__':
    ref = refvec()
    specs = json.loads(sys.argv[1])     # list of [dth, dp7, a_th, a_p7, w] as strings
    for sp in specs:
        dth, dp7, ath, ap7, w = [F(x) for x in sp]
        t0 = time.time()
        lo, hi = box_at(dth, dp7, ath, ap7, w)
        res = run_box(lo, hi, ref)
        wc = 'EMPTY' if res['empty'] else '%.5f' % float(res['core'])
        print(sp, 'core W', wc, 'rounds', res['rounds'], 'alive', res.get('alive'), '%.0f s' % (time.time() - t0), flush=True)
