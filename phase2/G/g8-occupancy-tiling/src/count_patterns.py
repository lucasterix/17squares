# count_patterns.py -- g8: occupancy-pattern elimination measurement.
# Forbidden family = all translations/D4 images (inside the n x n grid) of the proven minimal infeasible
# tile sets (from minsets JSON files; certificates are re-verified here by the independent checker).
# Counts: full patterns (N of n*n tiles) by the column DP and (optionally) by DFS enumeration; Burnside
# for D4 orbits (for n even only the two diagonal reflections can fix an odd-size pattern -- checked);
# half-container kill rates (columns 0..n/2-1, k tiles).
import sys, os, json, math, time
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'src'))
import checkcert
from occ_driver import placements, minimal_only, cellmask, d4_masks, run

def load_sets(files, hmax=None):
    shapes, info = [], []
    for f in files:
        d = json.load(open(f))
        h = Fr(d['h'])
        if hmax is not None and h < Fr(hmax):
            raise ValueError('set file %s proven at h=%s < required %s' % (f, h, hmax))
        for r in d['minimal']:
            cells = [tuple(c) for c in r['cells']]
            checkcert.check(cells, h, r['cert'])     # raises on failure
            shapes.append(cells)
            info.append(dict(file=os.path.basename(f), size=len(cells), nodes=r.get('nodes')))
    return shapes, info

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=6)
    ap.add_argument('--N', type=int, default=17)
    ap.add_argument('--h', required=True, help='tile side (rational) of the target; set files must be proven at h_file >= h')
    ap.add_argument('--sets', nargs='+', required=True)
    ap.add_argument('--modes', default='dp,half,diag')
    ap.add_argument('--refs', default='', help='json file: {name: [cells...]} reference patterns')
    ap.add_argument('--weights', default='', help='json: {"w": [n*n ints], "M": int}')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    t0 = time.time()
    shapes, info = load_sets(a.sets, hmax=a.h)
    masks = minimal_only(placements(shapes, a.n))
    res = dict(n=a.n, N=a.N, h=a.h, n_shapes=len(shapes), n_masks=len(masks), shape_sizes=sorted(i['size'] for i in info))
    groups, gnames = [], []
    if a.refs:
        R = json.load(open(a.refs))
        for name, cells in R.items():
            gm = d4_masks([tuple(c) for c in cells], a.n)
            groups.append(sorted(set(gm))); gnames.append(name)
            killed = [any((m & f) == f for f in masks) for m in gm]
            res.setdefault('ref_killed', {})[name] = killed
    W, M = None, 0
    if a.weights:
        wj = json.load(open(a.weights)); W, M = wj['w'], wj['M']
    for mode in a.modes.split(','):
        out, err = run(mode, a.n, a.N, masks, groups, W, M)
        res[mode] = out.strip().split('\n')
        res[mode + '_stderr'] = err.strip().split('\n')[-3:]
    res['groups'] = gnames
    res['C_total'] = math.comb(a.n * a.n, a.N)
    res['time_s'] = round(time.time() - t0, 1)
    json.dump(res, open(a.out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if not k.endswith('stderr')}, indent=0)[:3000])

if __name__ == '__main__':
    main()
