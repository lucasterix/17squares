# occ_lp.py -- g8: occupancy-first + S2 LP cell tree (FLOAT experiment, like S2 itself).
# For a fixed angle profile (classes 0 deg / 45 deg ...) at side L, a k x k tiling of the centre domain,
# and the class-blind surviving tile patterns (exact tile-set table), enumerate LABELLED patterns
# (which tiles hold which class) up to D4, restrict every square's centre box to its tile, and run the
# unmodified S2 engine (copied in ../s2copy, sym=False: class-internal labels are fixed by tile order).
# Report: number of labelled patterns, killed by the per-unit container test, LP-subtree nodes (sum).
import sys, os, json, math, time, itertools
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 's2copy'))
from engine import Profile, Engine, verify_packing
import highspy

def grid_maps(k):
    return [lambda a, b: (a, b), lambda a, b: (k - 1 - a, b), lambda a, b: (a, k - 1 - b), lambda a, b: (k - 1 - a, k - 1 - b),
            lambda a, b: (b, a), lambda a, b: (k - 1 - b, a), lambda a, b: (b, k - 1 - a), lambda a, b: (k - 1 - b, k - 1 - a)]

def canon_labelled(cls_sets, k):
    """cls_sets: tuple of frozensets (one per class). D4 must map every class to itself (true for 0/45)."""
    best = None
    for f in grid_maps(k):
        img = tuple(tuple(sorted(f(a, b) for a, b in S)) for S in cls_sets)
        if best is None or img < best:
            best = img
    return best

_ENG = {}
def run_pattern(prof, classes, cls_tiles, L, k, max_nodes, branch):
    """classes: list of lists of square indices per class (profile order); cls_tiles: tuple of sorted tile
    lists per class.  Returns (status, nodes, cpu).  One engine per profile is reused: dfs() resets rows and
    status; the container box and the HiGHS column bounds are replaced by the tile boxes."""
    n = prof.n
    h = (L - 1.0) / k
    key = id(prof)
    if key not in _ENG:
        e = Engine(prof, sym=False, box='fbbt', branch=branch)
        _ENG[key] = (e, e.lo0.copy(), e.hi0.copy())
    eng, lo_c, hi_c = _ENG[key]
    lo = lo_c.copy(); hi = hi_c.copy()
    for c, sq in enumerate(classes):
        for i, (a, b) in zip(sq, cls_tiles[c]):
            x0, x1 = 0.5 + a * h, 0.5 + (a + 1) * h
            y0, y1 = 0.5 + b * h, 0.5 + (b + 1) * h
            lo[i] = max(lo[i], x0); hi[i] = min(hi[i], x1)
            lo[n + i] = max(lo[n + i], y0); hi[n + i] = min(hi[n + i], y1)
    if np.any(lo > hi):
        return 'killed_container', 0, 0.0
    eng.lo0 = lo; eng.hi0 = hi
    idx = np.arange(eng.nv, dtype=np.int32)
    eng.h.changeColsBounds(eng.nv, idx, lo, hi)
    res = eng.dfs(max_nodes=max_nodes, stop_on_packing=True)
    if res['packing'] is not None:
        return 'PACKING', res['nodes'], res['cpu']
    return ('complete' if res['complete'] else 'incomplete'), res['nodes'], res['cpu']

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--angles', required=True)       # e.g. "0*8,45*2"
    ap.add_argument('--L', type=float, required=True)
    ap.add_argument('--k', type=int, default=4)
    ap.add_argument('--patterns', required=True)     # json: list of class-blind surviving patterns (cell lists), mod nothing
    ap.add_argument('--out', required=True)
    ap.add_argument('--max_nodes', type=int, default=200000)
    ap.add_argument('--branch', default='failfirst_viol')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--stop_on_packing', action='store_true')
    ap.add_argument('--sample', type=int, default=0)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--time_limit', type=float, default=1e18)
    a = ap.parse_args()
    angles = []
    for part in a.angles.split(','):
        v, m = part.split('*'); angles += [float(v)] * int(m)
    prof = Profile(angles, a.L)
    classes = prof.classes
    sizes = [len(c) for c in classes]
    pats = json.load(open(a.patterns))
    labelled = set()
    for S in pats:
        S = [tuple(c) for c in S]
        # assign classes: choose disjoint subsets of sizes
        def rec(rem, ci, acc):
            if ci == len(sizes):
                labelled.add(canon_labelled(tuple(acc), a.k)); return
            for sub in itertools.combinations(sorted(rem), sizes[ci]):
                rec([c for c in rem if c not in sub], ci + 1, acc + [tuple(sorted(sub))])
        rec(S, 0, [])
    labelled = sorted(labelled)
    n_all = len(labelled)
    if a.sample and a.sample < len(labelled):
        import random
        rnd = random.Random(a.seed)
        labelled = rnd.sample(labelled, a.sample)
    if a.limit:
        labelled = labelled[:a.limit]
    out = open(a.out, 'w')
    tot = dict(labelled_all=n_all, labelled=len(labelled), killed_container=0, complete=0, incomplete=0, PACKING=0, nodes=0, cpu=0.0)
    t0 = time.process_time()
    for lp in labelled:
        st, nodes, cpu = run_pattern(prof, classes, lp, a.L, a.k, a.max_nodes, a.branch)
        tot[st] += 1; tot['nodes'] += nodes; tot['cpu'] += cpu
        out.write(json.dumps(dict(p=[list(map(list, s)) for s in lp], st=st, nodes=nodes)) + '\n')
        if (a.stop_on_packing and st == 'PACKING') or time.process_time() - t0 > a.time_limit:
            tot['stopped_early'] = True
            break
    tot['cpu_total'] = time.process_time() - t0
    import statistics
    nl = [json.loads(l)['nodes'] for l in open(a.out)] if False else None
    out.write(json.dumps(dict(kind='total', **tot)) + '\n')
    out.close()
    print(json.dumps(tot))

if __name__ == '__main__':
    main()
