"""T1 (SIX-TILT) class minima, FLOAT.  Class C(alpha, m): at most m squares with unsigned tilt > alpha.
Encoded by constraining 17-m chosen squares to unsigned tilt <= alpha (squares are unlabelled, so this is WLOG).
Two chain types per spec: 'seed' (a catalogued basin, keep m of its large tilts, clamp the others to alpha, then
in-class compression + monotonic basin hopping) and 'blind' (random in-class start, shaken compression, MBH).
Usage: run_t1.py OUT.jsonl SEED 'alpha:m:seconds[:mode],...'   mode in {mix, blind, seed}
"""
import sys, json, time, math, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine_s6 import Ctx, minimize_E, squeeze, compress, mbh, clamp_class, feasible_start, tilts_deg, class_ok, FEAS
from core_s6 import sep_min, normalize
from polish_s6 import polish_robust

N = 17
HP = math.pi / 2
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
ALERT = WS + '/phase2/ALERT_CANDIDATE_BELOW_U.md'
U = 4.675530093604550951634


def load_seeds():
    seeds = []
    seen = set()
    for l in open(WS + '/phase1/C/catalogue.jsonl'):
        r = json.loads(l)
        b = r['basin']
        if b in seen:
            continue
        seen.add(b)
        seeds.append(('cat:' + b, np.array(r['X'], float), r['L']))
    for r in json.load(open(WS + '/work/probe-structure/basins_all.json')):
        if r['L'] > 4.75:
            continue
        sq = np.array(r['sq'], float)
        X = np.concatenate([sq[:, 0], sq[:, 1], sq[:, 2]])
        key = 'ba:%.6f:%s' % (r['L'], r.get('tau_sorted', '')[:60])
        if key in seen:
            continue
        seen.add(key)
        seeds.append((key, X, r['L']))
    seeds.sort(key=lambda s: s[2])
    return seeds


def finish(X, L, ctx, alpha, m, t0, meta):
    """polish inside the class, validate, return record."""
    n = ctx.n
    tb = {}
    t = X[2 * n:]
    for i in range(n):
        if ctx.cm[i]:
            c = HP * math.floor(t[i] / HP + 0.5)
            tb[i] = (c - ctx.tau, c + ctx.tau)
    out = polish_robust(X, n, tb=tb)
    Xp, Lp = out['X'], out['L']
    ok_p = out['maxover'] < 1e-11 and sep_min(Xp, n, Lp) >= -1e-11
    okc_p, tau_p = class_ok(Xp, ctx, m, alpha)
    Xn, Ln = normalize(X, n)
    ok_s = sep_min(Xn, n, Ln) >= -1e-9
    okc_s, tau_s = class_ok(Xn, ctx, m, alpha, tol=1e-5)
    rec = dict(meta)
    rec.update(alpha=alpha, m=m, L_squeeze=float(Ln), feas_squeeze=bool(ok_s), class_squeeze=bool(okc_s),
               L_polish=float(Lp), feas_polish=bool(ok_p), class_polish=bool(okc_p),
               tau_sorted=sorted([round(float(x), 3) for x in (tau_p if ok_p else tau_s)], reverse=True),
               cpu_s=round(time.process_time() - t0, 2))
    best = None
    if ok_p and okc_p:
        best = (Lp, Xp)
    if ok_s and okc_s and (best is None or Ln < best[0]):
        best = (Ln, Xn)
    if best is not None:
        rec['L'] = float(best[0])
        rec['X'] = [float(v) for v in best[1]]
        if best[0] < U - 1e-9:
            with open(ALERT, 'a') as f:
                f.write('# ALERT (p2-s6-scout run_t1): float-feasible in-class configuration below U\n')
                f.write(json.dumps(rec) + '\n')
    else:
        rec['L'] = None
    return rec


def seed_chain(seed, alpha, m, rng, trial, hops, maxfail, deadline):
    name, X0, Lseed = seed
    t0 = time.process_time()
    X, L0 = normalize(X0, N)
    tau = tilts_deg(X, N)
    big = np.where(tau > alpha)[0]
    order = big[np.argsort(-tau[big])]
    if len(big) <= m:
        keep = list(big)
    elif trial == 0:
        keep = list(order[:m])
    else:
        keep = list(rng.choice(big, m, replace=False))
    cm = np.ones(N, np.int64)
    cm[keep] = 0
    ctx = Ctx(N, cm, math.radians(alpha))
    Y = clamp_class(X, ctx)
    Y, L = feasible_start(Y, ctx, L0, grow=1.01, tries=60)
    if Y is None:
        return dict(kind='seed', seed=name, trial=trial, L=None, note='no feasible start')
    Y, L = compress(Y, L, ctx, rng, r0=0.01, rmin=0.0025, stage_fail=60, stage_hops=200)
    Y, L, acc = mbh(Y, L, ctx, rng, hops, maxfail, deadline=deadline)
    return finish(Y, L, ctx, alpha, m, t0, dict(kind='seed', seed=name, L_seed=float(Lseed), trial=trial,
                                               keep=[int(k) for k in keep], acc=acc))


def blind_start(rng, alpha, m, L0):
    x = rng.uniform(0.5, L0 - 0.5, N)
    y = rng.uniform(0.5, L0 - 0.5, N)
    t = rng.uniform(-math.radians(alpha), math.radians(alpha), N) * rng.choice([0.05, 0.3, 1.0])
    mode = int(rng.integers(0, 3))
    if mode == 0:     # free squares uniform angles
        t[:m] = rng.uniform(0, HP, m)
    elif mode == 1:   # free squares share one angle (block-like), placed as a tilted strip/lattice
        a = rng.uniform(math.radians(max(alpha, 5)), math.pi / 4) * rng.choice([-1.0, 1.0])
        ca, sa = math.cos(a), math.sin(a)
        cx, cy = rng.uniform(1.2, L0 - 1.2, 2)
        r = int(rng.integers(1, 4))
        for k in range(m):
            u = (k % 3) - 1.0
            v = (k // 3) - 0.5 * r
            x[k], y[k] = cx + u * ca - v * sa, cy + u * sa + v * ca
        t[:m] = a + rng.normal(0, 0.03, m)
        x = np.clip(x, 0.5, L0 - 0.5)
        y = np.clip(y, 0.5, L0 - 0.5)
    else:             # free squares near 45 deg
        t[:m] = math.pi / 4 + rng.normal(0, 0.1, m)
    return np.concatenate([x, y, t])


def blind_chain(alpha, m, rng, hops, maxfail, deadline):
    t0 = time.process_time()
    cm = np.ones(N, np.int64)
    cm[:m] = 0
    ctx = Ctx(N, cm, math.radians(alpha))
    L0 = 5.1
    X = blind_start(rng, alpha, m, L0)
    X = clamp_class(X, ctx)
    X, L = feasible_start(X, ctx, L0, grow=1.03, tries=30)
    if X is None:
        return dict(kind='blind', L=None, note='no feasible start')
    X, L = compress(X, L, ctx, rng)
    X, L, acc = mbh(X, L, ctx, rng, hops, maxfail, deadline=deadline)
    return finish(X, L, ctx, alpha, m, t0, dict(kind='blind', acc=acc))


def main():
    out, seed, specs = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    rng = np.random.default_rng(seed)
    seeds = load_seeds()
    f = open(out, 'a')
    for spec in specs.split(','):
        parts = spec.split(':')
        alpha, m, secs = float(parts[0]), int(parts[1]), float(parts[2])
        mode = parts[3] if len(parts) > 3 else 'mix'
        tstart = time.process_time()
        wall0 = time.time()
        si = 0
        trial = 0
        best = None
        nch = 0
        while time.process_time() - tstart < secs and time.time() - wall0 < 2.5 * secs:
            deadline = time.time() + 120
            use_seed = (mode == 'seed') or (mode == 'mix' and nch % 2 == 0)
            try:
                if use_seed:
                    rec = seed_chain(seeds[si], alpha, m, rng, trial, 1500, 120, deadline)
                    si += 1
                    if si >= len(seeds):
                        si = 0
                        trial += 1
                else:
                    rec = blind_chain(alpha, m, rng, 3000, 150, deadline)
            except Exception as e:  # keep the campaign alive; log the failure
                rec = dict(kind='error', err=repr(e)[:300])
            nch += 1
            rec['spec'] = spec
            f.write(json.dumps(rec) + '\n')
            f.flush()
            if rec.get('L') is not None and (best is None or rec['L'] < best):
                best = rec['L']
        f.write(json.dumps(dict(kind='spec_done', spec=spec, chains=nch, best=best,
                                cpu_s=round(time.process_time() - tstart, 1))) + '\n')
        f.flush()


if __name__ == '__main__':
    main()
