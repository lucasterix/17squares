"""cons-free: candidate pool builder (post-hoc clustering; DISCOVERY floats only).

Collects every runner record (starts.jsonl) under the given campaign directories, re-validates each
feasible configuration with an independent float implementation (68 vertices vs walls, 136 pairs by
the separating-axis test on the 4 edge normals), and clusters modulo relabelling and the 8 symmetries
of the container.  Clustering is post-hoc; it was never imposed during search.

Distance d(A,B) (explicit metric): centres are taken relative to the container centre; for each of the
8 container symmetries g, the bottleneck assignment minimises over bijections sigma the value
max_i ( |p_i - g q_sigma(i)| + fold(theta_i - g.theta_sigma(i)) ), where fold(a) is the distance of a to
the nearest multiple of pi/2 (in radians, so in [0, pi/4]); reflections map theta -> -theta.
d = min over g.  Also reported: the max centre distance and max folded angle difference of that matching.

Usage: python pool.py OUT.json DIR [DIR ...]   (DIR contains */starts.jsonl or starts.jsonl)
"""
import glob
import json
import math
import os
import sys

HALF_PI = math.pi / 2


def fold(a):
    a = math.fmod(a, HALF_PI)
    if a < 0:
        a += HALF_PI
    return min(a, HALF_PI - a)


def cfg_arrays(cfg):
    L = float(cfg['L'])
    sq = [(float(s['x']), float(s['y']), float(s['theta'])) for s in cfg['squares']]
    return L, sq


def float_residuals(L, sq):
    P = []
    ax = []
    for x, y, t in sq:
        c, s = math.cos(t), math.sin(t)
        P.append([(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        ax.append(((c, s), (-s, c)))
    wall = min(min(x, y, L - x, L - y) for V in P for x, y in V)
    pair = math.inf
    worst = None
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            best = -math.inf
            for n in ax[i] + ax[j]:
                a = [n[0] * x + n[1] * y for x, y in P[i]]
                b = [n[0] * x + n[1] * y for x, y in P[j]]
                best = max(best, min(b) - max(a), min(a) - max(b))
            if best < pair:
                pair, worst = best, (i, j)
    return wall, pair, worst


SYMS = []
for swap in (0, 1):
    for fx in (0, 1):
        for fy in (0, 1):
            SYMS.append((swap, fx, fy))


def apply_sym(sym, x, y, t):
    swap, fx, fy = sym
    if swap:
        x, y = y, x
    if fx:
        x = -x
    if fy:
        y = -y
    refl = (swap + fx + fy) % 2 == 1
    return x, y, (-t if refl else t)


def bottleneck(cost):
    n = len(cost)
    vals = sorted(set(v for row in cost for v in row))

    def ok(th):
        match = [-1] * n

        def aug(i, seen):
            for j in range(n):
                if cost[i][j] <= th and not seen[j]:
                    seen[j] = True
                    if match[j] < 0 or aug(match[j], seen):
                        match[j] = i
                        return True
            return False
        for i in range(n):
            if not aug(i, [False] * n):
                return None
        return match
    lo, hi = 0, len(vals) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(vals[mid]) is not None:
            hi = mid
        else:
            lo = mid + 1
    return vals[lo], ok(vals[lo])


def distance(A, B):
    (LA, sa), (LB, sb) = A, B
    pa = [(x - LA / 2, y - LA / 2, t) for x, y, t in sa]
    best = None
    for g in SYMS:
        pb = [apply_sym(g, x - LB / 2, y - LB / 2, t) for x, y, t in sb]
        cost = [[math.hypot(p[0] - q[0], p[1] - q[1]) + fold(p[2] - q[2]) for q in pb] for p in pa]
        v, match = bottleneck(cost)
        if best is None or v < best[0]:
            md = max(math.hypot(pa[match[j]][0] - pb[j][0], pa[match[j]][1] - pb[j][1]) for j in range(len(pb)))
            ma = max(fold(pa[match[j]][2] - pb[j][2]) for j in range(len(pb)))
            best = (v, md, ma, g)
    return {'d': best[0], 'max_centre_dist': best[1], 'max_folded_angle_rad': best[2], 'symmetry_swap_fx_fy': list(best[3])}


def angle_summary(sq):
    degs = sorted(round(math.degrees(fold(t)) * (1 if math.fmod(t, HALF_PI) >= 0 else 1), 1) for _, _, t in sq)
    tilted = [d for d in degs if d > 0.5]
    return {'n_tilted_gt_0.5deg': len(tilted), 'folded_deg_sorted': degs}


def main():
    out = sys.argv[1]
    recs = []
    cutoff = float(os.environ.get('POOL_CUTOFF', '4.70'))
    above = {}
    for d in sys.argv[2:]:
        for f in sorted(glob.glob(os.path.join(d, '**', 'starts.jsonl'), recursive=True)):
            slp = {}
            sf = os.path.join(os.path.dirname(f), 'slp.jsonl')
            if os.path.exists(sf):
                for line in open(sf, encoding='utf-8'):
                    q = json.loads(line)
                    slp[q['start']] = q['config']
            for ln, line in enumerate(open(f, encoding='utf-8')):
                r = json.loads(line)
                if not r.get('ok'):
                    # runner v3: a near-feasible fixed-L result, dilation-repaired and SLP-polished, is a float packing
                    cfg = (r.get('near') or {}).get('config_slp_feasible')
                    if cfg and float(cfg['L']) < cutoff:
                        recs.append((cfg, f, ln, r, 'near_repaired_slp'))
                    continue
                cfg = r.get('config_slp') or slp.get(r['start']) or r['config']
                if float(cfg['L']) >= cutoff:
                    key = '%.4f' % float(cfg['L'])
                    above[key] = above.get(key, 0) + 1
                    continue
                recs.append((cfg, f, ln, r, 'feasible'))
    items = []
    for cfg, f, ln, r, kind in recs:
        L, sq = cfg_arrays(cfg)
        w, p, worst = float_residuals(L, sq)
        items.append({'L': L, 'L_str': cfg['L'], 'file': f.replace('\\', '/'), 'line': ln, 'start': r['start'], 'seed': r['seed'],
                      'family': r['family'], 'kind': kind, 'wall': w, 'pair': p, 'worst_pair': worst, 'arr': (L, sq), 'cfg': cfg})
    items.sort(key=lambda it: it['L'])
    clusters = []
    TH = float(os.environ.get('POOL_TH', '0.05'))
    for it in items:
        placed = False
        for c in clusters:
            if abs(c['rep']['L'] - it['L']) > 0.01:
                continue
            dd = distance(c['rep']['arr'], it['arr'])
            if dd['d'] < TH:
                c['members'].append({'file': it['file'], 'line': it['line'], 'L': it['L']})
                placed = True
                break
        if not placed:
            clusters.append({'rep': it, 'members': [{'file': it['file'], 'line': it['line'], 'L': it['L']}]})
        if len(clusters) > 400:
            break
    res = []
    for k, c in enumerate(clusters):
        it = c['rep']
        res.append({'cluster': k, 'L_repaired_numeric': it['L_str'], 'family': it['family'], 'kind': it['kind'], 'seed': it['seed'], 'start': it['start'],
                    'source': it['file'], 'line': it['line'], 'float_min_wall_residual': it['wall'], 'float_min_pair_residual': it['pair'],
                    'worst_pair': it['worst_pair'], 'n_members': len(c['members']), 'angles': angle_summary(it['arr'][1]),
                    'config': it['cfg']})
    best_by_family = {}
    for it in items:
        if it['family'] not in best_by_family:
            best_by_family[it['family']] = {'L': it['L_str'], 'source': it['file'], 'line': it['line']}
    summary = {'n_feasible_records_below_cutoff': len(items), 'cutoff_L': cutoff, 'feasible_records_at_or_above_cutoff_by_L4': above, 'cluster_threshold_d': TH,
               'side_used': 'SLP-polished side when available (config_slp or slp.jsonl), else the runner dilation-repaired side', 'n_clusters': len(res), 'best_by_family': best_by_family,
               'residual_convention': 'wall = min over 68 vertices of min(x,y,L-x,L-y); pair = min over 136 pairs of max over the 4 edge normals of max(minB-maxA, minA-maxB); nonnegative = feasible (floats, discovery only)',
               'clustering': 'post-hoc, modulo relabelling and 8 container symmetries; metric documented in pool.py',
               'clusters': res}
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(summary, f, indent=1)
        f.write('\n')
    print('records', len(items), 'clusters', len(res))
    for c in res[:15]:
        print(c['cluster'], c['L_repaired_numeric'][:12], c['family'], c['n_members'], c['angles']['n_tilted_gt_0.5deg'], '%.1e %.1e' % (c['float_min_wall_residual'], c['float_min_pair_residual']))


if __name__ == '__main__':
    main()
