"""b4-forcing task (3b): neighbouring-basin census around the non-chain basins (FLOAT tool).
Push-down MBH (search_push.py) funnels every non-chain seed into E1 or Burns, so it cannot find chain-free minima.
Here we sample LOCAL minima near each seed without monotone descent: perturb the seed (random strength, several
perturbation kinds of strand C's engine), restore feasibility by dilation, SLSQP-polish (strand C polish_robust) and
classify the endpoint with the chain grammars C1/C2 (straight), C3 (corner turns), C4 (off-corner), C3+1, C3+2
(turnbudget.py).  Seeds: every catalogued basin below 4.70 whose b2 class is N or n (plus B062).
ALERT rule as in search_push.py.
Usage: python search_local.py <out.jsonl> <worker> <nworkers> <wall_seconds> <sigma_scale> [nonchain|chain]
(chain: seeds = catalogued S/B/G basins below 4.69, i.e. chain-tight basins; used with sigma_scale 2 to break chains)
"""
import sys, os, json, time
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import search_push as SP  # noqa: E402
from polish import polish_robust, dilate  # noqa: E402
from core import sep_min  # noqa: E402
from engine import perturb  # noqa: E402
import turnbudget as TB  # noqa: E402


def classify_all(P, L):
    out = SP.classify(P, L)
    for k in (1, 2):
        try:
            r = TB.budget_chain(P, L, k)
            out['c3p%d' % k] = float(r['slack'])
            if k == 1:
                out['c3p1_nsq'] = len(r['squares'])
        except Exception as e:  # pragma: no cover
            out['tb_err'] = repr(e)
    return out


def main():
    outp, w, nw, wall, sc = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    which = sys.argv[6] if len(sys.argv) > 6 else 'nonchain'
    seeds = [s for q, s in enumerate(SP.load_seeds(which)) if q % nw == w]
    rng = np.random.default_rng(777 + 31 * w + int(1000 * sc))
    T0 = time.time()
    k = 0
    with open(outp, 'a') as fo:
        while time.time() - T0 < wall:
            seed = seeds[k % len(seeds)]
            k += 1
            X, n = SP.P_to_X(seed['P'])
            L = float(seed['L'])
            kind = int(rng.integers(0, 7))
            if kind in (1, 5):
                kind = 6  # relocations are too destructive for a local census
            Y, kind = perturb(X, n, L, rng, kind)
            if kind == 0:  # global jiggle: rescale its strength
                Y = X + (Y - X) * sc * 0.3
            # restore feasibility with the overlap energy at a slightly larger side, then squeeze (strand C engine)
            ok = False
            Lt = L * (1.0 + 0.004 * sc)
            for _ in range(6):
                Zt = SP.scale_to(Y, n, L, Lt)
                if SP.minimize_E(Zt, n, Lt) <= SP.FEAS:
                    ok = True
                    break
                Lt *= 1.01
            if not ok:
                continue
            Z, Lz = SP.squeeze(Zt, n, Lt)
            try:
                out = polish_robust(Z, n)
            except Exception as e:
                fo.write(json.dumps(dict(seed=seed['id'], err=repr(e))) + '\n'); fo.flush()
                continue
            Lp = float(out['L']); mo = float(out['maxover'])
            rec = dict(seed=seed['id'], seedL=seed['L'], seedcls=seed['cls'], kind=kind, L=Lp, maxover=mo,
                       t=time.time() - T0)
            if mo < 1e-11 and Lp < 4.70:
                P = SP.X_to_P(out['X'], n)
                rec['tilts'] = SP.tilts_deg(P)
                rec['P'] = P.tolist()
                rec.update(classify_all(P, Lp))
                if Lp < SP.U - 1e-9:
                    with open(SP.ALERT, 'a') as fa:
                        fa.write('# ALERT from b4-forcing search_local.py\n\nL = %.15f, maxover %.3e, seed %s\n\nP = %s\n' % (
                            Lp, mo, seed['id'], json.dumps(P.tolist())))
            fo.write(json.dumps(rec) + '\n'); fo.flush()


if __name__ == '__main__':
    main()
