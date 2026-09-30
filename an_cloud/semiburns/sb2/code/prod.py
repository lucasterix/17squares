"""SEMI-Burns production: adaptive parameter-tree tiling of the pocket tube (primary path).
usage: prod.py SPEC.json OUT.jsonl CERTDIR [max_depth] [budget]
SPEC: {rp, ra, target, beta_range, s14_range, s4_range, s16_range, beta_pieces, s14_pieces, s4_pieces, s16_pieces}
(all rational strings, radians). One JSON line per root cell: {root: [beta, s14, s4, s16], tree: node}
node = {cert, sha} | {split: 'beta'|'s14'|'s4'|'s16', at, kids: [node, node]} | {open: true, min_open}"""
import sys, os, json, time, itertools, hashlib
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tile

KEYS = ('beta', 's14', 's4', 's16')
SCALE = {'beta': F(1, 1) / tile.deg(1) * F(1, 20), 's14': F(1), 's4': F(1), 's16': F(1)}   # 1 deg ~ 0.05 length


def solve_node(params, sp, certdir, tag, depth, max_depth, budget, stats):
    beta, s14, s4, s16 = params
    box = tile.cell_box(F(sp['rp']), F(sp['ra']), beta, s14, s4, s16)
    cert, st = tile.solve_cell(box, F(sp['target']), budget)
    stats['cells'] += 1; stats['cpu'] += st['cpu']
    if cert is not None:
        fn = os.path.join(certdir, '%s.json' % tag)
        s = json.dumps(cert); open(fn, 'w').write(s)
        stats['leaves'] += 1
        return {'cert': fn, 'sha256': hashlib.sha256(s.encode()).hexdigest(), 'evals': st['evals'], 'cpu': st['cpu']}
    if depth >= max_depth:
        stats['open'] += 1
        return {'open': True, 'min_open': st['min_open'], 'err': st['err']}
    # split the parameter with the largest scaled width
    k = max(range(4), key=lambda i: (params[i][1] - params[i][0]) * SCALE[KEYS[i]])
    a, b = params[k]
    if b - a <= 0:
        stats['open'] += 1
        return {'open': True, 'min_open': st['min_open'], 'err': st['err'], 'nosplit': True}
    m = (a + b) / 2
    kids = []
    for j, (lo, hi) in enumerate(((a, m), (m, b))):
        p2 = list(params); p2[k] = (lo, hi)
        kids.append(solve_node(tuple(p2), sp, certdir, tag + '_%s%d' % (KEYS[k], j), depth + 1, max_depth, budget, stats))
    return {'split': KEYS[k], 'at': str(m), 'kids': kids}


def main():
    sp = json.load(open(sys.argv[1])); out = sys.argv[2]; certdir = sys.argv[3]
    max_depth = int(sys.argv[4]) if len(sys.argv) > 4 else 3; budget = int(sys.argv[5]) if len(sys.argv) > 5 else 40
    os.makedirs(certdir, exist_ok=True)
    done = set()
    if os.path.exists(out):
        for l in open(out):
            done.add(json.dumps(json.loads(l)['root']))
    pieces = [[(F(a), F(b)) for a, b in sp[k + '_pieces']] for k in KEYS]
    for idx, params in enumerate(itertools.product(*pieces)):
        key = json.dumps([[str(a), str(b)] for a, b in params])
        if key in done:
            continue
        stats = dict(cells=0, leaves=0, open=0, cpu=0.0)
        t0 = time.time()
        tree = solve_node(params, sp, certdir, 'c%04d' % idx, 0, max_depth, budget, stats)
        rec = {'root': json.loads(key), 'idx': idx, 'tree': tree, 'stats': stats, 'wall': round(time.time() - t0, 1)}
        with open(out, 'a') as f:
            f.write(json.dumps(rec) + '\n')
        print(json.dumps({'idx': idx, 'stats': stats}), flush=True)


if __name__ == '__main__':
    main()
