"""Distance of pool configurations from E1 (read ONLY for this report, after batches B1 and B2 were
complete and recorded).  E1 = archive/legacy_workspace/candidate_data.json (x, y, theta used).
Metrics: catools.dist (full bottleneck, see its docstring) and dist_trim(k): the same but the bijection
may leave k squares of each configuration unmatched (robust to up to k rattlers).
usage: python e1_distance.py POOL.json OUT.json"""
import json
import math
import sys
from pathlib import Path

import catools

ROOT = Path(__file__).resolve().parents[5]


def e1_config():
    d = json.loads((ROOT / 'archive/legacy_workspace/candidate_data.json').read_text(encoding='utf-8'))
    return {'L': d['L'], 'squares': [{'x': q['x'], 'y': q['y'], 'theta': repr(math.atan2(float(q['sin']), float(q['cos'])))} for q in d['squares']]}


def max_matching(cost, th):
    n = len(cost)
    match = [-1] * n

    def aug(u, seen):
        for v in range(n):
            if cost[u][v] <= th and not seen[v]:
                seen[v] = True
                if match[v] < 0 or aug(match[v], seen):
                    match[v] = u
                    return True
        return False
    return sum(aug(u, [False] * n) for u in range(n))


def dist_trim(A_cfg, B_cfg, k):
    LA, A = catools.fl(A_cfg)
    LB, B = catools.fl(B_cfg)
    B = [(x * LA / LB, y * LA / LB, t) for x, y, t in B]
    best = None
    for img in catools.sym_images(LA, B):
        cost = [[math.hypot(a[0] - b[0], a[1] - b[1]) + abs(catools.fold(a[2] - b[2])) for b in img] for a in A]
        vals = sorted(set(v for r in cost for v in r))
        lo, hi = 0, len(vals) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if max_matching(cost, vals[mid]) >= len(A) - k:
                hi = mid
            else:
                lo = mid + 1
        best = vals[lo] if best is None else min(best, vals[lo])
    return best


def main():
    pool = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    e1 = e1_config()
    out = []
    for c in pool['candidates']:
        members = [c] + c['cluster_members'][:0]
        row = {'id': c['id'], 'L': c['L'], 'family': c['family'], 'start_idx': c['start_idx'], 'campaign_dir': c['campaign_dir'],
               'dist_full': catools.dist(e1, c['config']), 'dist_trim1': dist_trim(e1, c['config'], 1),
               'dist_trim2': dist_trim(e1, c['config'], 2), 'dist_trim3': dist_trim(e1, c['config'], 3)}
        out.append(row)
        print(row)
    res = {'E1_source': 'archive/legacy_workspace/candidate_data.json (read after B1, B2 complete; distance report only)',
           'E1_L': e1['L'], 'metric': catools.dist.__doc__.strip() + ' | dist_trimK: same, up to K squares unmatched.',
           'rows': out}
    Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
