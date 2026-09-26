"""
GO-evidence protocol (ii) (FLOAT): complete enumeration of random subtrees versus the estimator's prediction.

For a config c (profile, L, variant): choose a depth d (task: subtrees of 1e4-1e6 nodes; automatic choice from the
Knuth raw data of c: the smallest d whose mean single-dive suffix estimate X_d over the dives reaching d is
<= target_mean (default 1e5)), sample n_sub subtree roots at depth d by uniform-child dives from the root (dives
that end above d are discarded and redrawn), and for every root:
  prediction = Knuth estimate of the subtree size from N_pred dives started at the subtree root (engine state
               restored exactly; the same estimator as the full-tree estimate), also reported for the first 100;
  exact      = complete DFS of the subtree (Engine23.dfs_from; node count exact for the float engine), capped
               at cap nodes (censored: size >= cap).
Calibration ratio = sum(pred) / sum(exact) over the subtrees (aggregate bias) and the median of pred/exact; the
config passes iff both lie in [1/3, 3] and no subtree is censored (a censored subtree counts as failure unless
its prediction is >= cap as well).
"""
import os, sys, json, time, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine import OUT_BRANCH, DECIDED
from estimator import batch_seeds
import est23

BASE = os.path.dirname(HERE)


def suffix_means(dks, dmax=60):
    """dks: (M, DMAX) branching factors (padded -1).  mean over dives reaching depth d (i.e. d_1..d_d >= 1) of
    X_d = 1 + d_{d+1} + d_{d+1} d_{d+2} + ...  (index: dks[:, d] is the branching factor of the depth-d node)."""
    M, D = dks.shape
    out = []
    for d in range(min(D, dmax)):
        reach = np.all(dks[:, :d] >= 1, axis=1) if d > 0 else np.ones(M, dtype=bool)
        if reach.sum() < 20:
            break
        sub = dks[reach, d:].astype(np.float64)
        sub = np.where(sub < 0, 0.0, sub)
        prod = np.ones(sub.shape[0]); x = np.ones(sub.shape[0])
        for k in range(sub.shape[1]):
            prod = prod * sub[:, k]
            x += prod
            if not np.any(prod > 0):
                break
        out.append(dict(d=d, reach=int(reach.sum()), mean=float(x.mean()), median=float(np.median(x)),
                        q90=float(np.quantile(x, 0.9))))
    return out


def dive_from_state(eng, st, rng):
    """Knuth dive from a saved (expanded) node state; returns X (subtree estimate) and the number of evals."""
    eng.restore(st)
    x = 1.0; prod = 1.0
    kids = st['kids']; q = st['q']; lo = st['lo']; hi = st['hi']
    ne = 0
    while kids:
        prod *= len(kids)
        x += prod
        f = kids[rng.integers(len(kids))]
        eng.add_face_row(f)
        eng.status[q] = DECIDED
        out, kids2, lo, hi = eng.eval_node(lo.copy(), hi.copy())
        ne += 1
        if out != OUT_BRANCH:
            break
        kids = kids2; q = eng.branch_pair
    eng.reset()
    return x, ne


def run(c, profs, outdir, log=print):
    name = 'SUB_' + est23.cfg_name(c)
    eng, desc, cs = est23.build_engine(c, profs)
    n_sub = int(c.get('n_sub', 30)); N_pred = int(c.get('N_pred', 1000)); cap = int(c.get('cap', 1_000_000))
    tlim = float(c.get('time_limit_sub', 900))
    t_all = time.process_time()
    d = c.get('d')
    sm = None
    if d is None or d == 'auto':
        raw = np.load(os.path.join(BASE, 'raw', est23.cfg_name(c) + '.npz'))
        dks = raw['dks'].reshape(-1, raw['dks'].shape[-1])
        sm = suffix_means(dks)
        target = float(c.get('target_mean', 1e5))
        d = None
        for rec in sm:
            if rec['mean'] <= target:
                d = rec['d']; break
        if d is None:
            d = sm[-1]['d']
        log('  %s: auto depth d=%d (%s)' % (name, d, [r for r in sm if r['d'] == d]))
    d = int(d)
    seeds = batch_seeds(est23.seed_of(name), 3)
    rng_root = np.random.default_rng(seeds[0]); rng_pred = np.random.default_rng(seeds[1])
    subs = []
    tries = 0
    while len(subs) < n_sub and tries < 50 * n_sub:
        tries += 1
        ds, faces, out, lp = eng.dive_path(rng_root, max_depth=d)
        if len(faces) < d or out != OUT_BRANCH:
            continue
        path = faces[:d]
        # state at the subtree root (engine is at the node after dive_path with max_depth=d)
        lo, hi = eng.last_box
        st = eng.save_state(lo, hi, eng.last_kids, eng.branch_pair)
        t0 = time.process_time()
        xs = []; nev = 0
        for k in range(N_pred):
            x, ne = dive_from_state(eng, st, rng_pred)
            xs.append(x); nev += ne
        xs = np.array(xs)
        tp = time.process_time() - t0
        t1 = time.process_time()
        ex = eng.dfs_from(path, max_nodes=cap, time_limit=tlim, stop_on_packing=True)
        te = time.process_time() - t1
        rec = dict(k=len(subs), path=path, pred=float(xs.mean()), pred100=float(xs[:100].mean()),
                   pred_relvar=float(xs.var(ddof=1) / xs.mean() ** 2), exact=ex['nodes'], complete=ex['complete'],
                   replay_ok=ex['replay_ok'], packing=ex['packing'] is not None, maxdepth=ex.get('maxdepth'),
                   cpu_pred=tp, cpu_exact=te, pred_evals=nev)
        rec['ratio'] = rec['pred'] / rec['exact'] if rec['exact'] else None
        subs.append(rec)
        log('  %s sub %d: exact=%s%s pred=%.4g (100: %.4g) ratio=%.3f cpu %.0f+%.0f' %
            (name, rec['k'], rec['exact'], '' if rec['complete'] else '+ (censored)', rec['pred'], rec['pred100'],
             rec['ratio'], tp, te))
        if rec['packing']:
            log('!! packing leaf inside a subtree of %s (check)' % name)
    ok = [s for s in subs if s['complete']]
    cens = [s for s in subs if not s['complete']]
    sp = sum(s['pred'] for s in subs); se = sum(s['exact'] for s in subs)
    ratios = np.array([s['ratio'] for s in subs])
    summ = dict(config=c, name=name, variant_desc=desc, d=d, suffix_means=sm, n_sub=len(subs), N_pred=N_pred, cap=cap,
                censored=len(cens), pooled_ratio=float(sp / se) if se else None,
                pooled_ratio_100=float(sum(s['pred100'] for s in subs) / se) if se else None,
                median_ratio=float(np.median(ratios)) if len(ratios) else None,
                q10_ratio=float(np.quantile(ratios, 0.1)) if len(ratios) else None,
                q90_ratio=float(np.quantile(ratios, 0.9)) if len(ratios) else None,
                frac_within_3=float(np.mean((ratios >= 1 / 3) & (ratios <= 3))) if len(ratios) else None,
                exact_sizes=[s['exact'] for s in subs], subtrees=subs,
                cpu_s=float(time.process_time() - t_all), finished=time.strftime('%Y-%m-%d %H:%M:%S'))
    pr = summ['pooled_ratio']; mr = summ['median_ratio']
    summ['pass_factor3'] = bool(pr is not None and 1 / 3 <= pr <= 3 and mr is not None and 1 / 3 <= mr <= 3
                                and all(s['complete'] or s['pred'] >= cap for s in subs))
    with open(os.path.join(outdir, name + '.json'), 'w') as f:
        json.dump(summ, f, indent=1)
    log('DONE %s d=%d pooled=%.3f median=%.3f censored=%d pass=%s cpu=%.0f' %
        (name, d, pr or -1, mr or -1, len(cens), summ['pass_factor3'], summ['cpu_s']))
    return summ
