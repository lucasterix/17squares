"""Item 4 (cons-frame-fix-check): own exact check of the V2a-S971 L3 realisation (producer file
teams/team-b/runs/20260924-05/cons-frame/repair_v1/exact_levels_v3/L3_V2a-S971_core_greedy_frame_v3.json).

Exact rational arithmetic only (fractions.Fraction).  Square i: centre (x, y), orientation (cos, sin) with
cos^2 + sin^2 = 1 checked exactly, side 1.  Checks:
  (1) containment: every vertex in [0, L]^2 (boundary contact allowed);
  (2) interior-disjointness of every pair: some edge normal of either square weakly separates the two squares
      (projection intervals overlap in at most one point).  For two convex polygons this is equivalent to disjoint
      interiors: 0 is not interior to the Minkowski difference P - Q iff one facet inequality of P - Q fails strictly
      at 0 or holds with equality, and the facet normals of P - Q are edge normals of P or Q;
  (3) L > U: U lies in the open isolating interval (9351/2000, 11689/2500) of inputs/reference_U.json; the sign
      change of the reference polynomial on that interval is checked here, and L > 11689/2500 is checked exactly;
  (4) provenance: the 7 tilted squares equal (exactly) squares [9,11,12,13,14,15,16] of the committed export
      V2a-S971_ref_4p67857483.exact.json, and the file's L equals the export's L; frame squares are axis-parallel.
Replay: python check4_exact.py   (writes check4_exact.json)
"""
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
PROD = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260924-05', 'cons-frame')
FILE = os.path.join(PROD, 'repair_v1', 'exact_levels_v3', 'L3_V2a-S971_core_greedy_frame_v3.json')
EXPORT = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260923-01', 'cons-lpx', 'exact', 'V2a-S971_ref_4p67857483.exact.json')
REFU = os.path.join(PROD, 'inputs', 'reference_U.json')
H = F(1, 2)


def load(p):
    d = json.load(open(p, encoding='utf-8'))
    L = F(d['L'])
    sq = [(F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])) for s in d['squares']]
    return L, sq


def verts(s):
    x, y, c, si = s
    return [(x + c * p - si * q, y + si * p + c * q) for (p, q) in ((-H, -H), (H, -H), (H, H), (-H, H))]


def proj(vs, n):
    v = [a * n[0] + b * n[1] for (a, b) in vs]
    return min(v), max(v)


def main():
    L, sq = load(FILE)
    out = {'file': os.path.relpath(FILE, ROOT).replace(os.sep, '/'), 'n': len(sq)}
    if len(sq) != 17:
        raise RuntimeError('not 17 squares')
    for s in sq:
        if s[2] * s[2] + s[3] * s[3] != 1:
            raise RuntimeError('cos^2+sin^2 != 1')
    V = [verts(s) for s in sq]
    wall = min(min(a, b, L - a, L - b) for vs in V for (a, b) in vs)
    out['min_wall_margin'] = str(wall)
    out['containment'] = wall >= 0
    worst = None
    touching = 0
    for i in range(17):
        for j in range(i + 1, 17):
            best = None
            for s in (sq[i], sq[j]):
                for n in ((s[2], s[3]), (-s[3], s[2])):
                    a0, a1 = proj(V[i], n)
                    b0, b1 = proj(V[j], n)
                    gap = max(b0 - a1, a0 - b1)   # >= 0 means weak separation along n
                    if best is None or gap > best:
                        best = gap
            if best < 0:
                raise RuntimeError('pair %d,%d overlaps (best separation %s)' % (i, j, best))
            if best == 0:
                touching += 1
            if worst is None or best < worst:
                worst = best
    out['min_pair_separation'] = str(worst)
    out['pairs_touching'] = touching
    out['interior_disjoint'] = True
    # (3) L versus U
    ru = json.load(open(REFU, encoding='utf-8'))
    co = [int(c) for c in ru['coefficients_descending']]
    lo, hi = F(ru['isolating_interval'][0]), F(ru['isolating_interval'][1])

    def pv(t):
        r = F(0)
        for c in co:
            r = r * t + c
        return r
    out['U_poly_sign_change_on_interval'] = (pv(lo) > 0) != (pv(hi) > 0)
    out['L_float'] = float(L)
    out['L_gt_U_upper_end'] = L > hi
    # (4) provenance
    Le, se = load(EXPORT)
    out['L_equals_export_L'] = L == Le
    tilted = [s for s in sq if s[3] != 0]
    core_export = [se[i] for i in (9, 11, 12, 13, 14, 15, 16)]
    out['n_tilted'] = len(tilted)
    out['tilted_equal_export_core_9_11_12_13_14_15_16'] = sorted(tilted) == sorted(core_export)
    wrong_core = [se[i] for i in (9, 10, 11, 13, 14, 15, 16)]
    out['tilted_equal_census_v1_literal_core_9_10_11_13_14_15_16'] = sorted(tilted) == sorted(wrong_core)
    out['frame_axis_parallel'] = all((s[2], s[3]) in ((1, 0), (0, 1), (-1, 0), (0, -1)) for s in sq if s[3] == 0 or s[2] == 0)
    out['all_ok'] = bool(out['containment'] and out['interior_disjoint'] and out['U_poly_sign_change_on_interval']
                         and out['L_gt_U_upper_end'] and out['L_equals_export_L']
                         and out['tilted_equal_export_core_9_11_12_13_14_15_16'])
    with open(os.path.join(HERE, 'check4_exact.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    print(json.dumps(out, sort_keys=True))
    return 0 if out['all_ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
