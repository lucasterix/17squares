"""Stage-0 M4 control, version stage0_m4_v1 (exact; Fractions only).

Reproduces the master's exact countercheck (research/master/construction-gate-20260925/check_class_invariance.py,
output CLASS_INVARIANCE_CHECK.json pinned in inputs/master/) through THIS implementation:
  * the rigid group motion is built with sn_exact_expand_v1.expand_group (the exact mirror of the engine's
    expansion): group {2,6,9,15} of W, offsets from the group centroid (mean of centres), rotation (3/5, 4/5), D4
    element 0, then the translation that centres the group's bounding box in [0, L_W];
  * every one of the 17 resulting poses must equal the master's poses EXACTLY;
  * k (tilts > 1/64, decided exactly by sn_classify_v1) must go 7 -> 11 for both our state and the master's state;
  * internal distances of the group preserved exactly, all squares contained (the state is NOT a packing claim);
  * the short-neighbour graph is recomputed from the actual poses before and after (reported; M4: labels are not
    invariant); the float classifier applied to the double version of the moved state must also give k = 11.
usage: python controls/stage0_m4_v1.py [--out controls/results/m4.json]
"""
import argparse, math, os, sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import control_common_v1 as K  # noqa: E402
import sn_classify_v1 as C  # noqa: E402
import sn_exact_expand_v1 as X  # noqa: E402

GROUP = [2, 6, 9, 15]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=K.p('controls/results/m4.json'))
    a = ap.parse_args()
    t = K.Timer()
    Lw, rows = C.exact_rows(K.load_pinned('inputs/WITNESS_SIMPLE.json'))
    master = K.load_pinned('inputs/master/CLASS_INVARIANCE_CHECK.json')
    Lm, mrows = C.exact_rows(master)
    gx = sum(rows[i][0] for i in GROUP) / len(GROUP)
    gy = sum(rows[i][1] for i in GROUP) / len(GROUP)
    sq = [(i, rows[i][0] - gx, rows[i][1] - gy, rows[i][2], rows[i][3]) for i in GROUP]
    c, s = F(3, 5), F(4, 5)
    moved0 = X.expand_group(sq, F(0), F(0), c, s, 0)
    vs = [v for q in moved0.values() for v in X.vertices(q)]
    sx = (Lw - min(v[0] for v in vs) - max(v[0] for v in vs)) / 2
    sy = (Lw - min(v[1] for v in vs) - max(v[1] for v in vs)) / 2
    moved = X.expand_group(sq, sx, sy, c, s, 0)
    out = [moved.get(i, rows[i]) for i in range(len(rows))]
    equal_master = Lm == Lw and all(tuple(out[i]) == tuple(mrows[i]) for i in range(len(rows)))
    dist_ok = all((out[i][0] - out[j][0]) ** 2 + (out[i][1] - out[j][1]) ** 2 == (rows[i][0] - rows[j][0]) ** 2 + (rows[i][1] - rows[j][1]) ** 2
                  for i in GROUP for j in GROUP)
    contained = all(X.contained(q, Lw) for q in out)
    cb, ca, cm = C.classify_exact(rows), C.classify_exact(out), C.classify_exact(mrows)
    fl = C.classify_float([(float(x), float(y), math.atan2(float(sn), float(cs))) for (x, y, cs, sn) in out])
    checks = {
        'our_rigid_motion_equals_master_state_exactly': equal_master,
        'k_before_7': cb['k'] == 7 and cb['k_decided'],
        'k_after_11_ours': ca['k'] == 11 and ca['k_decided'],
        'k_after_11_master_state': cm['k'] == 11 and cm['k_decided'],
        'internal_distances_preserved_exactly': dist_ok,
        'all_contained': contained,
        'float_classifier_k_11': fl['k'] == 11 and fl['k_decided'],
    }
    res = {'control': 'M4: reproduce the master k 7 -> 11 countercheck through this implementation', 'tool': 'controls/stage0_m4_v1.py',
           'inputs': {'W': K.PINNED['inputs/WITNESS_SIMPLE.json'], 'master_output': K.PINNED['inputs/master/CLASS_INVARIANCE_CHECK.json']},
           'group': GROUP, 'rotation': ['3/5', '4/5'], 'translation': [str(sx), str(sy)],
           'before': {'k': cb['k'], 'exceptional': cb['exceptional'], 'edges': cb['short_neighbour_edges'], 'components': cb['components']},
           'after': {'k': ca['k'], 'exceptional': ca['exceptional'], 'edges': ca['short_neighbour_edges'], 'components': ca['components']},
           'graph_changed': cb['short_neighbour_edges'] != ca['short_neighbour_edges'],
           'checks': checks, 'PASS': all(checks.values()), 'cost': t.done(),
           'scope': 'kinematic countercheck of the search parametrization (M4); the moved state is NOT a packing; group labels are not invariants'}
    K.write_result(a.out, res)
    print({'PASS': res['PASS'], 'checks': checks, 'graph_changed': res['graph_changed']})
    return 0 if res['PASS'] else 1


if __name__ == '__main__':
    sys.exit(main())
