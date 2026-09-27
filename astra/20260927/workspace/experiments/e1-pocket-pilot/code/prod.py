"""Production: tiles in (theta, phi7) around E1 with stiff window w; per tile design + bootstrap; certificate file.
Certificate JSON lines: {tile, lo, hi, w, rounds: [W^(0), W^(1), ...] (strings), alive: [[branches]...],
 certs: {bk|j|s: {row: lam}}, empty, core}."""
import sys, json, time
from fractions import Fraction as F
import numpy as np
import loc, word
from testloc import refvec
from boot import container_W
from explore import box_at, Wdesign, BRS
OBJS = [(loc.VI[(q, c)], s) for q in loc.SQ for c in 'xy' for s in (1, -1)] + [(loc.IL, -1)]
def design_set(lo, hi, ref, W, alive):
    certs = {}
    Wf = np.array([float(v) for v in W]); Wf[loc.IL] = 0.0
    for bk in alive:
        br = {'b313': int(bk[0]), 'b48': int(bk[1])}
        for (j, s) in OBJS:
            val, lam = loc.design(br, lo, hi, (j, s), Wf, np.array([float(v) for v in ref]))
            certs[(bk, j, s)] = lam
    return certs
def run_tile(lo, hi, ref, nr=8, ndesign=3):
    W = container_W(ref); rounds = [W]
    alive = sorted({'%d%d' % (b['b313'], b['b48']) for b in BRS}); alive_hist = [alive]
    empty_wit = {}; cert_rounds = []
    certs = None
    for r in range(nr):
        if r < ndesign:
            certs = design_set(lo, hi, ref, W, alive)
        cert_rounds.append(certs)
        bnd = {}
        for (bk, j, s), lam in certs.items():
            if bk not in alive: continue
            br = {'b313': int(bk[0]), 'b48': int(bk[1])}
            if lam is None: bnd[(bk, j, s)] = None; continue
            b, info = loc.rig_bound(br, lo, hi, (j, s), lam, W, ref)
            bnd[(bk, j, s)] = F(float(b.upper().mid())) + F(1, 10**12)
        newalive = []
        for bk in alive:
            bl = bnd.get((bk, loc.IL, -1))
            if bl is not None and ref[loc.IL] - bl > loc.ULOC_Q:
                empty_wit[bk] = r + 1
            else:
                newalive.append(bk)
        alive = newalive
        if not alive:
            rounds.append(None); alive_hist.append([])
            return dict(empty=True, rounds=rounds, alive=alive_hist, certs=cert_rounds, empty_wit=empty_wit, core=None)
        newW = list(W)
        for j in range(loc.NV - 1):
            vals = [max(bnd[(bk, j, 1)], bnd[(bk, j, -1)]) for bk in alive
                    if bnd.get((bk, j, 1)) is not None and bnd.get((bk, j, -1)) is not None]
            if len(vals) == len(alive):
                newW[j] = min(W[j], max(vals))
        newW = [F(-(-int(v*2**40)//1), 2**40) if v > 0 else v for v in newW]
        newW = [min(a, b) for a, b in zip(newW, W)]
        rounds.append(newW); alive_hist.append(list(alive))
        if newW == W and r >= ndesign - 1: break
        W = newW
    core = max(W[loc.VI[(q, c)]] for q in loc.CORE for c in 'xy')
    return dict(empty=False, rounds=rounds, alive=alive_hist, certs=cert_rounds, empty_wit=empty_wit, core=core)
def ser(res, lo, hi, tile, w):
    return dict(tile=tile, w=str(w), lo={k: str(v) for k, v in lo.items()}, hi={k: str(v) for k, v in hi.items()},
                empty=res['empty'], core=(None if res['core'] is None else str(res['core'])),
                rounds=[None if W is None else [str(v) for v in W] for W in res['rounds']], alive=res['alive'],
                empty_wit=dict(res['empty_wit']),
                certs=[{'%s|%d|%d' % k: (None if lam is None else {nm: int(v*2**40) for nm, v in lam.items()}) for k, lam in cs.items()}
                       for cs in dedup(res['certs'])])
def dedup(cr):
    out = []
    for cs in cr:
        if out and cs is out[-1][0]: out[-1][1] += 1
        else: out.append([cs, 1])
    return [cs for cs, n in out] + [] if False else [c for c, n in out]
if __name__ == '__main__':
    w = F(sys.argv[1]); a = F(sys.argv[2]); ths = [F(x) for x in sys.argv[3].split(',')]; p7s = [F(x) for x in sys.argv[4].split(',')]
    out = sys.argv[5]
    ref = refvec()
    fo = open(out, 'a')
    t0 = time.time()
    for dth in ths:
        for dp7 in p7s:
            lo, hi = box_at(dth, dp7, a, a, w)
            t1 = time.time()
            res = run_tile(lo, hi, ref)
            fo.write(json.dumps(ser(res, lo, hi, [str(dth), str(dp7), str(a)], w)) + '\n'); fo.flush()
            st = 'EMPTY' if res['empty'] else '%.5f' % float(res['core'])
            print('tile', str(dth), str(dp7), 'core', st, 'rounds', len(res['rounds']) - 1, '%.0f s' % (time.time() - t1), flush=True)
    print('TOTAL %.0f s' % (time.time() - t0), flush=True)
