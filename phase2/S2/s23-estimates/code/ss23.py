"""
Live Chen heuristic sampling (SS; Chen 1992, 'stratified sampling') for the S2 cell tree (FLOAT).

One probe: level-synchronous.  Level 0 = {(root, weight 1)}.  For every representative (v, w) of the current level
all children c of v are evaluated (eval_node); total += w per child; a child that is a branch node gets the stratum
b(c) = bucket of its LP slack t*(c) (max-margin LP, Engine23.lp_slack; bucket edges SLACK_EDGES, in length units);
leaves form their own stratum (nothing below them).  Inside a stratum the weights add and the representative is
replaced by the new node with probability w / W (reservoir), which keeps E[total] = tree size (unbiased).
Strata = (depth, slack bucket) because levels are synchronous.  Node states are saved/restored exactly
(Engine23.save_state/restore: same rows in the same order, cold-start LP), so the probe samples the same tree
as the Knuth dives and the complete DFS.
Budget: a repeat runs whole probes until its node-evaluation count reaches the budget (default: the node count of
the matching Knuth repeat, 'equal budget'); estimate = mean over the probes of the repeat.
"""
import os, sys, json, time, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine import Profile, verify_packing, OUT_BRANCH, OUT_PACKING, DECIDED
from estimator import batch_seeds
import est23

SLACK_EDGES = [1e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1, 3e-1]


def bucket(t):
    for k, e in enumerate(SLACK_EDGES):
        if t < e:
            return k
    return len(SLACK_EDGES)


def probe(eng, rng, root_state):
    total = 1.0
    nevals = 0
    level = [(root_state, 1.0)]
    depth = 0
    maxw = 0
    packings = 0
    while level:
        strata = {}
        for (S, w) in level:
            for f in S['kids']:
                eng.restore(S)
                eng.add_face_row(f)
                eng.status[S['q']] = DECIDED
                out, kids, lo, hi = eng.eval_node(S['lo'].copy(), S['hi'].copy())
                nevals += 1
                total += w
                if out == OUT_PACKING:
                    packings += 1
                if out != OUT_BRANCH:
                    continue
                t = eng.lp_slack()
                b = bucket(t)
                if b not in strata:
                    strata[b] = [eng.save_state(lo, hi, kids, eng.branch_pair), w]
                else:
                    W = strata[b][1] + w
                    if rng.random() < w / W:
                        strata[b][0] = eng.save_state(lo, hi, kids, eng.branch_pair)
                    strata[b][1] = W
        level = [(st, W) for st, W in strata.values()]
        maxw = max(maxw, len(level))
        depth += 1
    eng.reset()
    return total, nevals, depth, maxw, packings


def run(c, profs, outdir, log=print):
    name = 'SS_' + est23.cfg_name(c)
    eng, desc, cs = est23.build_engine(c, profs)
    R = int(c.get('R', 5))
    budget = c.get('budget_nodes')
    if budget is None:
        kn = json.load(open(os.path.join(os.path.dirname(outdir), 'est', est23.cfg_name(c) + '.json')))
        budget = int(kn['nodes_on_paths'] / kn['R'])       # equal budget: node evaluations of one Knuth repeat
    seeds = batch_seeds(est23.seed_of(name), R)
    # root
    eng.reset()
    lo = eng.lo0.copy(); hi = eng.hi0.copy()
    out, kids, lo, hi = eng.eval_node(lo, hi, first=True)
    reps = []
    t_all = time.process_time()
    if out != OUT_BRANCH:
        root_state = None
    else:
        root_state = eng.save_state(lo, hi, kids, eng.branch_pair)
    for r, sd in enumerate(seeds):
        rng = np.random.default_rng(sd)
        t0 = time.process_time()
        vals = []; used = 0; maxwidth = 0; pk = 0
        while used < budget:
            if root_state is None:
                vals.append(1.0); used += 1; break
            v, ne, dep, mw, p = probe(eng, rng, root_state)
            vals.append(v); used += ne + 1; maxwidth = max(maxwidth, mw); pk += p
        v = np.array(vals)
        m = v.mean()
        rv = v.var(ddof=1) / m ** 2 if len(v) > 1 else float('nan')
        reps.append(dict(repeat=r, estimate=float(m), probes=len(v), node_evals=int(used), sample_relvar=float(rv),
                         relvar_over_P=float(rv / len(v)) if len(v) > 1 else None, max_share=float(v.max() / v.sum()),
                         max_level_width=int(maxwidth), packing_leaves=int(pk), cpu_s=float(time.process_time() - t0)))
        log('  %s r=%d est=%.4g probes=%d relvar/P=%s cpu=%.0f' % (name, r, m, len(v), reps[-1]['relvar_over_P'],
                                                                 reps[-1]['cpu_s']))
        if pk:
            log('!! SS probe met %d PACKING leaves in %s (check!)' % (pk, name))
    ests = np.array([q['estimate'] for q in reps])
    summ = dict(config=c, name=name, variant_desc=desc, budget_nodes_per_repeat=int(budget), R=R, repeats=reps,
                est_mean=float(ests.mean()), est_min=float(ests.min()), est_max=float(ests.max()),
                markov_lower_bound_k2=float(ests.min() / 2), slack_edges=SLACK_EDGES,
                cpu_s=float(time.process_time() - t_all), finished=time.strftime('%Y-%m-%d %H:%M:%S'))
    with open(os.path.join(outdir, name + '.json'), 'w') as f:
        json.dump(summ, f, indent=1)
    log('DONE %s mean=%.4g [%.4g, %.4g] cpu=%.0f' % (name, summ['est_mean'], summ['est_min'], summ['est_max'],
                                                    summ['cpu_s']))
    return summ
