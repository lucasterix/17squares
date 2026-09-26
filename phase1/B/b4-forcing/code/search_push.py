"""b4-forcing, task (3): targeted search for packings with L < 4.70 WITHOUT a tight layered chain (FLOAT tool).

Strategy "push-down from non-chain basins": seeds = all catalogued basins below 4.70 whose b2 class is N or n
(no tight C1-C3 layered chain), plus L3 (B004), Cantrell (B006), 4.693989 (B062).  From each seed we run a
shaken compression (energy MBH at L(1-r)) followed by monotonic basin hopping (accept iff feasible strictly below the
current side), using the E1-agnostic engine of strand C (read-only import).  Every endpoint is SLSQP-polished
(strand C polish_robust) and classified by the b2 chain grammars:
  C1/C2 straight chain (cclib.best_straight_chain), C3 corner-turn multichain, C4 off-corner multichain,
  plus the C3+k turn-budget grammar of this directory (turnbudget.py) when available.
ALERT rule: any polished endpoint with maxover < 1e-11 and side < U - 1e-9 -> write ALERT file and stop.
Usage: python search_push.py <out.jsonl> <worker> <nworkers> <wall_seconds> [mode]
mode: 'push' (default: r0=0.004) or 'wide' (r0=0.02, larger shakes).
"""
import sys, os, json, time, math
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
C_CODE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/code'
B2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census'
sys.path.insert(0, C_CODE)
sys.path.insert(0, os.path.join(B2, 'src'))
sys.path.insert(0, HERE)
from engine import minimize_E, squeeze, scale_to, perturb, emb_at, FEAS  # noqa: E402
from polish import polish_robust  # noqa: E402
from core import sep_min  # noqa: E402
import cclib  # noqa: E402
import multichain as C3  # noqa: E402
import multichain_exact as C4  # noqa: E402
try:
    import turnbudget as TB  # noqa: E402
except Exception:  # pragma: no cover
    TB = None

U = 4.675530093604550951634
ALERT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/ALERT_CANDIDATE_BELOW_U.md'


def load_seeds(which='nonchain'):
    d = json.load(open(os.path.join(B2, 'census.json')))
    B = json.load(open(os.path.join(B2, 'data', 'basins_all_copy.json')))
    B.sort(key=lambda r: r['L'])
    byid = {'B%03d' % q: r for q, r in enumerate(B)}
    seeds = []
    for r in d['records']:
        if which == 'chain':
            ok = r['L'] < 4.69 and r['id'] in byid and r['mechanism'] in ('S', 'B', 'G')
        else:
            ok = r['L'] < 4.70 and r['id'] in byid and (r['mechanism'] in ('N', 'n') or r['id'] in ('B004', 'B006', 'B062'))
        if ok:
            seeds.append(dict(id=r['id'], L=r['L'], P=byid[r['id']]['sq'], cls=r['mechanism'],
                              slack=r['best_chain_slack']))
    seeds.sort(key=lambda s: s['L'])
    return seeds


def P_to_X(P):
    P = np.asarray(P, float)
    n = len(P)
    X = np.concatenate([P[:, 0], P[:, 1], P[:, 2]])
    return X, n


def X_to_P(X, n):
    return np.stack([X[:n], X[n:2 * n], X[2 * n:3 * n]], 1)


def classify(P, L):
    P = np.asarray(P, float)
    out = {}
    try:
        st = cclib.best_straight_chain(P, L, step_deg=0.05)
        out['straight'] = float(L - st['bound'])
        out['straight_phi'] = float(st['phi'])
    except Exception as e:  # pragma: no cover
        out['straight_err'] = repr(e)
    try:
        r3 = C3.multichain(P, L)
        out['c3'] = float(r3['slack']); out['c3_nsq'] = len(r3['squares']); out['c3_turns'] = r3['n_turn']
    except Exception as e:  # pragma: no cover
        out['c3_err'] = repr(e)
    try:
        r4 = C4.multichain(P, L)
        out['c4'] = float(r4['slack'])
    except Exception as e:  # pragma: no cover
        out['c4_err'] = repr(e)
    if TB is not None:
        try:
            for k in (1, 2):
                rk = TB.budget_chain(P, L, k)
                out['c3p%d' % k] = float(rk['slack'])
        except Exception as e:  # pragma: no cover
            out['tb_err'] = repr(e)
    return out


def tilts_deg(P):
    d = np.degrees(np.asarray(P)[:, 2]) % 90.0
    return sorted(round(float(x if x <= 45 else x - 90), 2) for x in d)


def run_chain(seed, rng, mode, tmax):
    X, n = P_to_X(seed['P'])
    L = float(seed['L'])
    # make sure the seed is feasible for the engine at L (tiny dilation if needed)
    Lc = L * (1 + 2e-6)
    X = scale_to(X, n, L, Lc)
    L = Lc
    if minimize_E(X, n, L) > FEAS:
        L *= 1.001
        X = scale_to(X, n, Lc, L)
        minimize_E(X, n, L)
    t0 = time.time()
    r0 = 0.004 if mode == 'push' else 0.02
    r = r0
    # stage 1: shaken compression from the seed
    while r >= 0.0005 and time.time() - t0 < tmax * 0.5:
        Lt = L * (1.0 - r)
        Y, f = emb_at(scale_to(X, n, L, Lt), n, Lt, rng, 300 if mode == 'push' else 500, 80)
        if f <= FEAS:
            X, L = squeeze(Y, n, Lt)
        else:
            r *= 0.5
    # stage 2: monotonic basin hopping
    fails = 0
    hops = 0
    while time.time() - t0 < tmax and fails < 400:
        hops += 1
        Lt = L - 1e-5
        Y, kind = perturb(scale_to(X, n, L, Lt), n, Lt, rng)
        if minimize_E(Y, n, Lt) <= FEAS:
            X, L = squeeze(Y, n, Lt)
            fails = 0
        else:
            fails += 1
    return X, n, L, hops


def main():
    outp, w, nw, wall = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    mode = sys.argv[5] if len(sys.argv) > 5 else 'push'
    seeds = load_seeds()
    mine = [s for q, s in enumerate(seeds) if q % nw == w]
    rng = np.random.default_rng(4040 + 17 * w + (0 if mode == 'push' else 1000))
    T0 = time.time()
    k = 0
    with open(outp, 'a') as fo:
        while time.time() - T0 < wall:
            seed = mine[k % len(mine)]
            k += 1
            tl = min(150.0, wall - (time.time() - T0))
            if tl < 20:
                break
            try:
                X, n, Lraw, hops = run_chain(seed, rng, mode, tl)
                out = polish_robust(X, n)
            except Exception as e:
                fo.write(json.dumps(dict(seed=seed['id'], err=repr(e))) + '\n'); fo.flush()
                continue
            Lp = float(out['L']); mo = float(out['maxover'])
            P = X_to_P(out['X'], n)
            rec = dict(seed=seed['id'], seedL=seed['L'], seedcls=seed['cls'], mode=mode, Lraw=float(Lraw), L=Lp,
                       maxover=mo, hops=hops, tilts=tilts_deg(P), P=P.tolist(), t=time.time() - T0)
            if mo < 1e-11:
                rec.update(classify(P, Lp))
                if Lp < U - 1e-9:
                    with open(ALERT, 'a') as fa:
                        fa.write('# ALERT from b4-forcing search_push.py\n\nL = %.15f, maxover %.3e, seed %s\n\nP = %s\n' % (
                            Lp, mo, seed['id'], json.dumps(P.tolist())))
            fo.write(json.dumps(rec) + '\n'); fo.flush()


if __name__ == '__main__':
    main()
