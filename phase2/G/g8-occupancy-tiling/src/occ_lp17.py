# occ_lp17.py -- g8: n = 17, occupancy-first + S2 LP tree for ONE angle class (FLOAT sampling experiment).
# Uniform class-blind survivors (rejection sampling against the proven forbidden family at the given h),
# uniformly random class labelling (which tiles hold which angle class), tile-restricted S2 engine
# (sym=False) at side L.  Output: fraction closed at the root, node statistics, and the implied size of the
# occupancy-first cover of this class (survivors x multinomial x mean nodes).
import sys, os, json, math, time, random
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'src'))
sys.path.insert(0, os.path.join(HERE, 's2copy'))
from engine import Profile
from occ_lp import run_pattern
from mc_check import d4

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--sets', required=True)
    ap.add_argument('--L', type=float, required=True)
    ap.add_argument('--K', type=int, default=500)
    ap.add_argument('--seed', type=int, default=17)
    ap.add_argument('--max_nodes', type=int, default=3000)
    ap.add_argument('--survivors_total', type=float, required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    angles = [0.0] * 10 + [-39.8049589797678] * 6 + [36.62378638344659]
    prof = Profile(angles, a.L)
    classes = prof.classes
    sizes = [len(c) for c in classes]
    n = 6
    shapes = []
    for f in a.sets.split(','):
        shapes += [[tuple(c) for c in r['cells']] for r in json.load(open(f))['minimal']]
    rows = []
    for sh in shapes:
        for T in d4(sh):
            wa = max(x for x, y in T) + 1; hb = max(y for x, y in T) + 1
            for oa in range(n - wa + 1):
                for ob in range(n - hb + 1):
                    v = np.zeros(36, np.float32)
                    for x, y in T:
                        v[(x + oa) * n + (y + ob)] = 1
                    rows.append(v)
    Mm = np.unique(np.array(rows), axis=0); sz = Mm.sum(1)
    rng = np.random.default_rng(a.seed); rnd = random.Random(a.seed)
    out = open(a.out, 'w')
    stats = dict(K=0, root_closed=0, complete=0, incomplete=0, PACKING=0, killed_container=0, nodes=[])
    t0 = time.process_time()
    while stats['K'] < a.K:
        X = np.zeros((2000, 36), np.float32)
        idx = np.argsort(rng.random((2000, 36)), axis=1)[:, :17]
        np.put_along_axis(X, idx, 1.0, axis=1)
        ok = ~((X @ Mm.T) == sz[None, :]).any(1)
        for x in X[ok]:
            if stats['K'] >= a.K:
                break
            cells = [(int(i) // 6, int(i) % 6) for i in np.nonzero(x)[0]]
            rnd.shuffle(cells)
            lab, p = [], 0
            for s in sizes:
                lab.append(sorted(cells[p:p + s])); p += s
            st, nodes, cpu = run_pattern(prof, classes, tuple(tuple(t) for t in lab), a.L, 6, a.max_nodes, 'failfirst_viol')
            stats['K'] += 1
            stats[st] = stats.get(st, 0) + 1
            stats['nodes'].append(nodes)
            if nodes <= 1 and st != 'PACKING':
                stats['root_closed'] += 1
            out.write(json.dumps(dict(lab=lab, st=st, nodes=nodes)) + '\n')
    nd = np.array(stats['nodes'], float)
    multinom = math.factorial(17) // math.prod(math.factorial(s) for s in sizes)
    labelled_raw = a.survivors_total * multinom
    summ = dict(K=stats['K'], root_closed=stats['root_closed'], complete=stats.get('complete', 0),
                incomplete=stats.get('incomplete', 0), PACKING=stats.get('PACKING', 0),
                killed_container=stats.get('killed_container', 0),
                mean_nodes=float(nd.mean()), median_nodes=float(np.median(nd)), max_nodes=float(nd.max()),
                frac_root_closed=stats['root_closed'] / stats['K'],
                multinomial=multinom, labelled_raw=labelled_raw, labelled_modD4_approx=labelled_raw / 8,
                est_nodes_modD4=labelled_raw / 8 * float(nd.mean()),
                est_open_after_root_modD4=labelled_raw / 8 * (1 - stats['root_closed'] / stats['K']),
                cpu=time.process_time() - t0)
    out.write(json.dumps(dict(kind='summary', **summ)) + '\n')
    print(json.dumps(summ))

if __name__ == '__main__':
    main()
