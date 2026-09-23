"""Structural description of pool representatives (FLOAT DISCOVERY, descriptive only).
usage: python describe_pool.py POOL.json OUT.json
Per representative: side, number of axis-parallel squares (|folded tilt| < 1e-6 rad), tilt groups (folded
angles equal to 1e-6 rad, signed), pair contacts (float pair residual < 1e-7), wall contacts (a vertex within
1e-7 of a wall), squares with no contact at all (free rattlers). Nothing here is a certificate."""
import json
import math
import sys
from pathlib import Path

import catools


def describe(cfg):
    L, sq = catools.fl(cfg)
    rows = [(x, y, math.cos(t), math.sin(t)) for x, y, t in sq]
    _, _, pairs = catools.residuals_generic(L, rows)
    cont = [ij for ij, g in pairs if g < 1e-7]
    wall = []
    for i, r in enumerate(rows):
        m = min(min(x, y, L - x, L - y) for x, y in catools.verts(*r))
        if m < 1e-7:
            wall.append(i)
    deg = [0] * 17
    for i, j in cont:
        deg[i] += 1
        deg[j] += 1
    ang = [catools.fold(t) for _, _, t in sq]
    groups = []
    for a in sorted(ang):
        if groups and abs(a - groups[-1][0]) < 1e-6:
            groups[-1][1] += 1
        else:
            groups.append([a, 1])
    return {'L': L, 'axis_parallel': sum(1 for a in ang if abs(a) < 1e-6),
            'tilt_groups_deg': [[round(math.degrees(a), 6), n] for a, n in groups if abs(a) >= 1e-6],
            'pair_contacts': len(cont), 'wall_touching_squares': len(wall),
            'free_squares_no_contact': [i for i in range(17) if deg[i] == 0 and i not in wall]}


def main():
    pool = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    out = []
    for c in pool['candidates']:
        d = describe(c['config'])
        d.update({'id': c['id'], 'family': c['family'], 'source': f"{c['campaign_dir']} start {c['start_idx']}",
                  'cluster_size': 1 + len(c.get('cluster_members', []))})
        out.append(d)
        print(d['id'], round(d['L'], 10), d['axis_parallel'], d['tilt_groups_deg'], d['pair_contacts'], d['wall_touching_squares'], d['free_squares_no_contact'])
    Path(sys.argv[2]).write_text(json.dumps({'note': __doc__, 'rows': out}, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
