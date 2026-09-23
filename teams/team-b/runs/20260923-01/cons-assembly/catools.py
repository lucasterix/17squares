"""cons-assembly tools (Python 3.12 stdlib only).

Subcommands
  validate FILE [--index I]   float re-validation of a decimal config (independent vertex-based
                              SAT code, NOT the JS shortcut formula): 68 vertices x 4 walls,
                              136 pairs x 4 edge normals.  DISCOVERY-LEVEL (floats).
  export FILE OUT [--index I] [--den D]
                              exact rational reconstruction (half-angle t -> c,s; rational centres;
                              uniform inflation of centres and L), checked by the master verifier.
  pool OUT DIR...             collect top configs of campaign dirs, validate, cluster modulo
                              relabelling and the 8 container symmetries (POST-HOC only).
  dist FILE_A FILE_B          explicit distance between two configs (definition in dist()).

Residual conventions (nonnegative = feasible, touching allowed):
  wall residual = min over the 4 vertices v of min(v_x, v_y, L-v_x, L-v_y)
  pair residual = max over the 4 edge normals n of both squares of
                  max(min(n.B)-max(n.A), min(n.A)-max(n.B))
"""
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'inputs'))
import verify_rational_packing as V  # noqa: E402  (master prototype, copied byte-identically)

QP = math.pi / 2


def fold(t):
    r = t - QP * round(t / QP)
    if r <= -math.pi / 4:
        r += QP
    return r


def load_config(path, index=None):
    d = json.loads(Path(path).read_text(encoding='utf-8'))
    if 'config' in d:
        d = d['config']
    elif 'top' in d:
        d = d['top'][index or 0]['config']
    elif 'candidates' in d:
        d = d['candidates'][index or 0]['config']
    elif 'results' in d:
        d = d['results'][index or 0]['config']
    return d


def fl(cfg):
    L = float(cfg['L'])
    sq = [(float(q['x']), float(q['y']), float(q['theta'])) for q in cfg['squares']]
    assert len(sq) == 17
    return L, sq


def verts(x, y, c, s):
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def residuals_generic(L, rows):
    """rows: list of (x,y,c,s) in any exact or float number type."""
    P = [verts(*r) for r in rows]
    wmin = None
    for poly in P:
        for (x, y) in poly:
            m = min(x, y, L - x, L - y)
            wmin = m if wmin is None else min(wmin, m)
    pmin, pairs = None, []
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            best = None
            for owner in (i, j):
                c, s = rows[owner][2], rows[owner][3]
                for nx, ny in ((c, s), (-s, c)):
                    a = [nx * x + ny * y for x, y in P[i]]
                    b = [nx * x + ny * y for x, y in P[j]]
                    g = max(min(b) - max(a), min(a) - max(b))
                    best = g if best is None else max(best, g)
            pairs.append(((i, j), best))
            pmin = best if pmin is None else min(pmin, best)
    return wmin, pmin, pairs


def validate(cfg):
    L, sq = fl(cfg)
    rows = [(x, y, math.cos(t), math.sin(t)) for x, y, t in sq]
    w, p, pairs = residuals_generic(L, rows)
    tight = sorted(pairs, key=lambda e: e[1])[:40]
    ncont = sum(1 for _, g in pairs if g < 1e-7)
    return {'L': L, 'min_wall_residual_float': w, 'min_pair_residual_float': p,
            'pair_contacts_below_1e-7': ncont,
            'angles_deg_folded': [round(math.degrees(fold(t)), 6) for _, _, t in sq],
            'tightest_pairs': [[list(ij), g] for ij, g in tight[:10]],
            'scope': 'floating-point discovery validation only; not a certificate'}


# ---------------- exact rational export ----------------
def rational_square(x, y, th, den):
    t = F(math.tan(fold(th) / 2)).limit_denominator(den)
    c = (1 - t * t) / (1 + t * t)
    s = 2 * t / (1 + t * t)
    return F(x).limit_denominator(den * 100), F(y).limit_denominator(den * 100), c, s


def export(cfg, den=10**7, max_rounds=60):
    L, sq = fl(cfg)
    base = [rational_square(x, y, th, den) for x, y, th in sq]
    Lr = F(L).limit_denominator(den * 100)
    # uniform inflation about the origin: centres * k, side L*k (k>1) adds margin (k-1)*h on walls
    # and (k-1)*|n.d| on the separating axis of each pair (see REPORT); search the smallest k tried.
    delta = F(1, 10**10)
    for _ in range(max_rounds):
        k = 1 + delta
        Lk = Lr * k
        # round L upward to a short decimal-denominator rational, then rescale centres to match
        Lk = F(math.ceil(Lk * 10**12), 10**12)
        kk = Lk / Lr
        rows = [(x * kk, y * kk, c, s) for x, y, c, s in base]
        data = {'L': f'{Lk.numerator}/{Lk.denominator}',
                'squares': [{'x': f'{x.numerator}/{x.denominator}', 'y': f'{y.numerator}/{y.denominator}',
                             'cos': f'{c.numerator}/{c.denominator}', 'sin': f'{s.numerator}/{s.denominator}'}
                            for x, y, c, s in rows]}
        out = V.verify(data)
        if out['geometry'] == 'PASS':
            return data, out, float(delta)
        delta *= 2
    return None, out, float(delta)


# ---------------- distance / clustering (post-hoc) ----------------
def sym_images(L, sq):
    """8 images under the container symmetry group D4 acting on [0,L]^2."""
    imgs = []
    for rot in range(4):
        for refl in (False, True):
            out = []
            for x, y, t in sq:
                X, Y, T = x, y, t
                if refl:
                    X, T = L - X, -T
                for _ in range(rot):
                    X, Y = L - Y, X        # rotation by +90 deg about the centre; angle unchanged mod pi/2
                out.append((X, Y, fold(T)))
            imgs.append(out)
    return imgs


def bottleneck(cost):
    n = len(cost)
    vals = sorted(set(v for row in cost for v in row))

    def perfect(th):
        match = [-1] * n

        def aug(u, seen):
            for v in range(n):
                if cost[u][v] <= th and not seen[v]:
                    seen[v] = True
                    if match[v] < 0 or aug(match[v], seen):
                        match[v] = u
                        return True
            return False
        return all(aug(u, [False] * n) for u in range(n))
    lo, hi = 0, len(vals) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if perfect(vals[mid]):
            hi = mid
        else:
            lo = mid + 1
    return vals[lo]


def dist(cfgA, cfgB):
    """d(A,B) = min over the 8 container symmetries g and all bijections pi of
       max_i ( |c_i^A - (g c^B)_{pi(i)}|_2 + |fold(theta_i^A - (g theta^B)_{pi(i)})| ),
       centres in absolute units after rescaling B's container to A's side; angles in radians."""
    LA, A = fl(cfgA)
    LB, B = fl(cfgB)
    B = [(x * LA / LB, y * LA / LB, t) for x, y, t in B]
    best = None
    for img in sym_images(LA, B):
        cost = [[math.hypot(a[0] - b[0], a[1] - b[1]) + abs(fold(a[2] - b[2])) for b in img] for a in A]
        d = bottleneck(cost)
        best = d if best is None else min(best, d)
    return best


def main():
    args = sys.argv[1:]
    cmd = args[0]
    idx = None
    if '--index' in args:
        idx = int(args[args.index('--index') + 1])
    if cmd == 'validate':
        print(json.dumps(validate(load_config(args[1], idx)), indent=1))
    elif cmd == 'export':
        den = int(args[args.index('--den') + 1]) if '--den' in args else 10**7
        cfg = load_config(args[1], idx)
        data, out, delta = export(cfg, den)
        outp = Path(args[2])
        if data is None:
            print(json.dumps({'export': 'FAILED', 'last': {k: v for k, v in out.items() if k != 'pair_witnesses'}}, indent=1))
            return 1
        outp.write_text(json.dumps(data, indent=1) + '\n', encoding='utf-8', newline='\n')
        print(json.dumps({'export': 'OK', 'path': str(outp), 'L_exact': data['L'], 'L_float': float(F(data['L'])),
                          'inflation_delta_relative': delta, 'L_numerical': cfg['L'],
                          'verifier': {k: v for k, v in out.items() if k != 'pair_witnesses'}}, indent=1))
    elif cmd == 'dist':
        print(dist(load_config(args[1], idx), load_config(args[2])))
    elif cmd == 'pool':
        pool(args[1], args[2:])
    return 0


def pool(outpath, dirs, keep=40, thresh=0.05):
    """Collect every 'top' config of each campaign summary; validate; greedy clustering:
       a config joins an existing cluster if dist() to its representative < thresh."""
    items = []
    for d in dirs:
        if Path(d).is_file():   # polished records written by polish_batch.js
            for r in json.loads(Path(d).read_text(encoding='utf-8'))['records']:
                items.append({'campaign_dir': r['campaign_dir'], 'family': r['family'], 'base_seed': r['base_seed'],
                              'start_idx': r['start_idx'], 'start_seed': r['start_seed'], 'params': r['params'],
                              'L_runner': r['L_runner'], 'polish': 'slp.js', 'polished_file': Path(d).as_posix(),
                              'L': float(r['config']['L']), 'config': r['config']})
            continue
        s = json.loads((Path(d) / 'summary.json').read_text(encoding='utf-8'))
        for r in s['top']:
            items.append({'campaign_dir': str(Path(d).as_posix()), 'family': s['family'], 'base_seed': s['base_seed'],
                          'start_idx': r['idx'], 'start_seed': r['seed'], 'params': r['params'],
                          'L': float(r['config']['L']), 'config': r['config']})
    items.sort(key=lambda e: e['L'])
    reps = []
    for it in items:
        v = validate(it['config'])
        it['min_wall_residual_float'] = v['min_wall_residual_float']
        it['min_pair_residual_float'] = v['min_pair_residual_float']
        it['angles_deg_folded'] = v['angles_deg_folded']
        for r in reps:
            same_value = ('polish' in r and 'polish' in it and abs(r['L'] - it['L']) < 1e-7)
            if same_value or (abs(r['L'] - it['L']) < 0.02 and dist(r['config'], it['config']) < thresh):
                r['cluster_members'].append({'family': it['family'], 'campaign_dir': it['campaign_dir'], 'start_idx': it['start_idx'], 'L': it['L'],
                                             'params': it['params'], 'dist_to_representative': round(dist(r['config'], it['config']), 4)})
                break
        else:
            it['cluster_members'] = []
            reps.append(it)
        if len(reps) >= keep:
            break
    for k, r in enumerate(reps):
        r['id'] = f'CA-{k:02d}'
    out = {'clustering': (f'POST-HOC greedy clustering, representative = lowest L; join if (both SLP-polished and |dL| < 1e-7: same local-optimum value) '
                          f'or (dist < {thresh} (catools.dist) and |dL| < 0.02). Not imposed during search. dist is dominated by rattlers, so equal-value '
                          'members may differ in rattler positions (reported as dist_to_representative).'),
           'n_input_configs': len(items), 'candidates': reps}
    Path(outpath).write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8', newline='\n')
    for r in reps[:25]:
        print(r['id'], r['family'], round(r['L'], 7), '%.1e %.1e' % (r['min_wall_residual_float'], r['min_pair_residual_float']), len(r['cluster_members']))


if __name__ == '__main__':
    sys.exit(main())
