"""Stage-0 control (a), version stage0_a_structure_v1 (exact; Fractions only).

Proposal item (a): recompute the short-neighbour components of W and of E1V (|c_i - c_j|^2 < 5/4, exact); both must
equal the six M2 components and share the same 13 edges.  Every intra-component pair of W must be disjoint (exact
separating gap >= 0) and every square of W contained in [0, L_W]; W's overlapping pairs must be exactly the ten
inter-component pairs of M2 (W is NOT a packing).  E1V must be an exact packing at L = V (all pairs, all walls).
usage: python controls/stage0_a_structure_v1.py [--out controls/results/a_structure.json]
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import control_common_v1 as K  # noqa: E402
import sn_classify_v1 as C  # noqa: E402
import sn_exact_expand_v1 as X  # noqa: E402


def analyse(data):
    L, rows = C.exact_rows(data)
    edges = C.graph_exact(rows)
    comps = C.components(len(rows), edges)
    cid = {i: k for k, c in enumerate(comps) for i in c}
    intra_bad, overl = [], []
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            g = X.sat_gap(rows[i], rows[j])
            if g < 0:
                overl.append([i, j])
                if cid[i] == cid[j]:
                    intra_bad.append([i, j])
    uncontained = [i for i, q in enumerate(rows) if not X.contained(q, L)]
    return {'L': str(L), 'edges': edges, 'components': comps, 'overlapping_pairs': overl, 'intra_component_overlaps': intra_bad,
            'uncontained': uncontained, 'k_exact': C.classify_exact(rows)['k']}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=K.p('controls/results/a_structure.json'))
    a = ap.parse_args()
    t = K.Timer()
    w = analyse(K.load_pinned('inputs/WITNESS_SIMPLE.json'))
    e = analyse(K.load_pinned('inputs/e1_rational_at_V.json'))
    checks = {
        'W_components_equal_M2': w['components'] == K.M2,
        'E1V_components_equal_M2': e['components'] == K.M2,
        'same_13_edges': w['edges'] == e['edges'] and len(w['edges']) == 13,
        'W_intra_component_pairs_disjoint': w['intra_component_overlaps'] == [],
        'W_all_contained': w['uncontained'] == [],
        'W_overlaps_are_the_ten_M2_pairs': sorted(w['overlapping_pairs']) == K.W_OVERLAPS,
        'E1V_is_exact_packing': e['overlapping_pairs'] == [] and e['uncontained'] == [],
    }
    res = {'control': '(a) components of W and E1V; W intra-component disjointness and containment', 'tool': 'controls/stage0_a_structure_v1.py',
           'inputs': {'W': K.PINNED['inputs/WITNESS_SIMPLE.json'], 'E1V': K.PINNED['inputs/e1_rational_at_V.json']},
           'W': w, 'E1V': e, 'checks': checks, 'PASS': all(checks.values()), 'cost': t.done(),
           'scope': 'exact structural facts of two pinned inputs; W is not a packing; no bound or class claim'}
    K.write_result(a.out, res)
    print({'PASS': res['PASS'], 'checks': checks})
    return 0 if res['PASS'] else 1


if __name__ == '__main__':
    sys.exit(main())
