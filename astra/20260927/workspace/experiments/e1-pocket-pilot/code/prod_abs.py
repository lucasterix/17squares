"""Absolute-mode tiles: box = product over the 16 word squares of [c_q - e_q, c_q + e_q] (degrees)."""
import sys, json, time
from fractions import Fraction as F
import numpy as np
import loc, loc_abs, word
from testloc import refvec
from boot import container_W
from explore import Wdesign, BRS
OBJS = [(loc.VI[(q, c)], s) for q in loc.SQ for c in 'xy' for s in (1, -1)] + [(loc.IL, -1)]
def run_abs(lo, hi, ref, nr=8, ndesign=3):
    W = container_W(ref); rounds = [W]
    alive = ['00', '01', '10', '11']; alive_hist = [alive]; cert_rounds = []; certs = None; empty_wit = {}
    for r in range(nr):
        if r < ndesign:
            certs = {}
            Wf = np.array([float(v) for v in W]); Wf[loc.IL] = 0.0
            for bk in alive:
                br = {'b313': int(bk[0]), 'b48': int(bk[1])}
                for (j, s) in OBJS:
                    certs[(bk, j, s)] = loc_abs.design(br, lo, hi, (j, s), Wf, np.array([float(v) for v in ref]))[1]
        cert_rounds.append(certs)
        bnd = {}
        for (bk, j, s), lam in certs.items():
            if bk not in alive: continue
            if lam is None: bnd[(bk, j, s)] = None; continue
            b, _ = loc_abs.rig_bound({'b313': int(bk[0]), 'b48': int(bk[1])}, lo, hi, (j, s), lam, W, ref)
            bnd[(bk, j, s)] = F(float(b.upper().mid())) + F(1, 10**12)
        newalive = []
        for bk in alive:
            bl = bnd.get((bk, loc.IL, -1))
            if bl is not None and ref[loc.IL] - bl > loc.ULOC_Q: empty_wit[bk] = r + 1
            else: newalive.append(bk)
        alive = newalive
        if not alive:
            rounds.append(None); alive_hist.append([])
            return dict(empty=True, rounds=rounds, alive=alive_hist, certs=cert_rounds, empty_wit=empty_wit, core=None)
        newW = list(W)
        for j in range(loc.NV - 1):
            vals = [max(bnd[(bk, j, 1)], bnd[(bk, j, -1)]) for bk in alive
                    if bnd.get((bk, j, 1)) is not None and bnd.get((bk, j, -1)) is not None]
            if len(vals) == len(alive): newW[j] = min(W[j], max(vals))
        newW = [F(-(-int(v*2**40)//1), 2**40) if v > 0 else v for v in newW]
        newW = [min(a, b) for a, b in zip(newW, W)]
        rounds.append(newW); alive_hist.append(list(alive))
        if newW == W and r >= ndesign - 1: break
        W = newW
    core = max(W[loc.VI[(q, c)]] for q in loc.CORE for c in 'xy')
    return dict(empty=False, rounds=rounds, alive=alive_hist, certs=cert_rounds, empty_wit=empty_wit, core=core)
def abs_box(eps, shift=None):
    c = loc_abs.e1_center(); lo, hi = {}, {}
    for q in loc.SQ:
        d = F(0) if shift is None else shift.get(q, F(0))
        e = eps if not isinstance(eps, dict) else eps[q]
        lo['a%d' % q] = c[q] + d - e; hi['a%d' % q] = c[q] + d + e
    return lo, hi
def ser_abs(res, lo, hi, eps, tag):
    return dict(kind='abs', tile=tag, eps=str(eps), lo={'a%d' % q: str(v) for q, v in lo.items()},
                hi={'a%d' % q: str(v) for q, v in hi.items()},
                empty=res['empty'], core=(None if res['core'] is None else str(res['core'])),
                rounds=[None if W is None else [str(v) for v in W] for W in res['rounds']], alive=res['alive'],
                empty_wit=dict(res['empty_wit']),
                certs=[{'%s|%d|%d' % k: (None if lam is None else {nm: int(v*2**40) for nm, v in lam.items()}) for k, lam in cs.items()}
                       for cs in _dedup(res['certs'])])
def _dedup(cr):
    out = []
    for cs in cr:
        if not out or cs is not out[-1]: out.append(cs)
    return out
if __name__ == '__main__':
    ref = refvec()
    outf = sys.argv[2] if len(sys.argv) > 2 else None
    for es in sys.argv[1].split(','):
        eps = F(es) + F(1, 10**6)
        lo, hi = abs_box(eps)
        lo2 = {q: lo['a%d' % q] for q in loc.SQ}; hi2 = {q: hi['a%d' % q] for q in loc.SQ}
        t0 = time.time()
        res = run_abs(lo2, hi2, ref)
        st = 'EMPTY' if res['empty'] else '%.5f' % float(res['core'])
        print('abs eps', es, 'core', st, 'rounds', len(res['rounds']) - 1, '%.0f s' % (time.time() - t0), flush=True)
        if outf:
            with open(outf, 'a') as fo:
                fo.write(json.dumps(ser_abs(res, lo2, hi2, F(es), ['abs', es])) + '\n')
