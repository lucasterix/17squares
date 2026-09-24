"""Own implementation (floats; triage only) of the trimmed D4 + relabelling distance defined in cons-pt's report
(d_K = min over the 8 symmetries of the smallest t such that K squares can be matched with cost <= t,
cost = |c_i - g c'_j| + fold(theta_i - eps_g theta'_j), centred coordinates rescaled to side 4.68).
Written independently of famdist_v1.js.  Checks, for every cluster of the producer's pools:
  (a) the stated nearest-reference d15 is reproduced (same reference id), and
  (b) the stated dist_E1_d15.
Writes famdist_check.json."""
import json, glob, math, os
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent / 'cons-infl'
HP = math.pi / 2
SYM = [(1, 0, 0, 1), (0, -1, 1, 0), (-1, 0, 0, -1), (0, 1, -1, 0), (1, 0, 0, -1), (-1, 0, 0, 1), (0, 1, 1, 0), (0, -1, -1, 0)]


def fold(t):
    return abs(t - HP * round(t / HP))


def norm(cfg):
    L = float(cfg['L']); s = 4.68 / L; out = []
    for q in cfg['squares']:
        if isinstance(q, (list, tuple)):
            x, y, t = float(q[0]), float(q[1]), float(q[2])
        else:
            x, y, t = float(q['x']), float(q['y']), float(q['theta'])
        out.append(((x - L / 2) * s, (y - L / 2) * s, t))
    return out


def matching_size(adj, n):
    # Hopcroft-Karp-free simple augmenting paths (n = 17)
    match = [-1] * n
    def try_(u, seen):
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                if match[v] < 0 or try_(match[v], seen):
                    match[v] = u
                    return True
        return False
    size = 0
    for u in range(n):
        if try_(u, [False] * n):
            size += 1
    return size


def dK(A, B, K):
    n = len(A); best = math.inf
    for (a, b, c, d) in SYM:
        eps = a * d - b * c
        C = [[math.hypot(A[i][0] - (a * B[j][0] + b * B[j][1]), A[i][1] - (c * B[j][0] + d * B[j][1])) + fold(A[i][2] - eps * B[j][2])
              for j in range(n)] for i in range(n)]
        vals = sorted(v for r in C for v in r if v < best)
        if not vals:
            continue
        def ok(t):
            adj = [[j for j in range(n) if C[i][j] <= t] for i in range(n)]
            return matching_size(adj, n) >= K
        if not ok(vals[-1]):
            continue
        lo, hi = 0, len(vals) - 1
        while lo < hi:
            m = (lo + hi) // 2
            if ok(vals[m]):
                hi = m
            else:
                lo = m + 1
        best = min(best, vals[lo])
    return best


refs = json.loads((O / 'inputs' / 'refs_pooled_v1.json').read_text(encoding='utf-8'))['refs']
rmap = {r['id']: norm(r) for r in refs}
E1 = [r for r in refs if r['src'] == 'E1']
E1n = norm(E1[0]) if E1 else None
res = {}
worst_nearest = 0.0
for f in sorted(glob.glob(str(O / 'pool' / '*.json'))):
    d = json.loads(Path(f).read_text(encoding='utf-8'))
    for cl in d['clusters']:
        A = norm(cl['config'])
        nr = cl.get('nearest_ref') or {}
        mine = dK(A, rmap[nr['id']], 15) if nr.get('id') in rmap else None
        e1 = dK(A, E1n, 15) if E1n else None
        key = os.path.basename(f) + ':c' + str(cl['cluster'])
        res[key] = {'L': cl['L'], 'stated_nearest': [nr.get('id'), nr.get('d15')], 'own_d15_to_that_ref': mine,
                    'stated_dist_E1_d15': cl.get('dist_E1_d15'), 'own_dist_E1_d15': e1,
                    'agree_nearest': (mine is not None and nr.get('d15') is not None and abs(mine - nr['d15']) < 1e-9),
                    'agree_E1': (e1 is not None and cl.get('dist_E1_d15') is not None and abs(e1 - cl['dist_E1_d15']) < 1e-9)}
        if mine is not None:
            worst_nearest = max(worst_nearest, mine)
summary = {'clusters': len(res), 'agree_nearest': sum(v['agree_nearest'] for v in res.values()),
           'agree_E1': sum(v['agree_E1'] for v in res.values()), 'max_own_d15_to_stated_nearest': worst_nearest,
           'clusters_with_own_d15_gt_0.08': [k for k, v in res.items() if v['own_d15_to_that_ref'] is not None and v['own_d15_to_that_ref'] > 0.08]}
(H / 'famdist_check.json').write_text(json.dumps({'summary': summary, 'clusters': res}, indent=1), encoding='utf-8')
print(json.dumps(summary, indent=1))
