"""Regression checks for joker_replay outputs (fast, no LP, no exact minima).
  python3 test_joker.py RUNS_DIR
For each written target: (1) the unchanged certifier replay (tbnb_certify.replay) accepts the tree; (2) every result
line's 'joker' provenance [base node, p, j] satisfies counts(target node) = counts(base node) - e_p + e_j against the
base events; (3) every excluded_lib leaf's library file equals the base vector it was copied from; (4) negative control:
a corrupted child list is rejected by the certifier replay."""
import os, sys, json, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tbnb_certify as tc
from tbnb_names import fname
from joker_replay import counts

RUNS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs')
CASES = [('jk_f6c1', 'base_f6_c0', True), ('jk_mini/t8', 'jk_mini/base_f10c3X', False),
         ('jk_med/t_c0v2', 'jk_med/base_c0', False), ('jk_med/t_c2v0', 'jk_med/base_c2', False)]
ok = True
for tgt, base, partial in CASES:
    T = os.path.join(RUNS, tgt); B = os.path.join(RUNS, base)
    root, nodes, results = tc.load(T)
    out = tc.replay(root, nodes, results, partial=True)
    leaves, openn = out
    assert partial or not openn, 'unexpected open nodes in ' + tgt
    broot, bnodes, bres = tc.load(B)
    nprov = 0
    for nid, r in results.items():
        if 'joker' not in r:
            continue
        b, p, j = r['joker']
        pk = (tuple(p[:4]), p[4], p[5]); jk = (tuple(j[:4]), j[4], j[5])
        exp = counts(bnodes[b]['classes']); exp[pk] -= 1; exp[jk] += 1; exp = +exp
        assert counts(nodes[nid]['classes']) == exp, 'provenance mismatch %s %s' % (tgt, nid)
        if r['status'] == 'excluded_lib' and r['lib'].startswith('J.'):
            lid = r['lib'].split('.', 2)[2]
            a = np.load(os.path.join(T, 'lib', fname(r['lib']) + '.npy')); bb = np.load(os.path.join(B, 'lib', fname(lid) + '.npy'))
            assert np.array_equal(a, bb), 'lib copy differs ' + r['lib']
        nprov += 1
    # negative control: drop one square from a child of the first split -> replay must fail
    sp = [n for n, r in results.items() if r['status'] == 'split']
    if sp:
        bad = copy.deepcopy(nodes); c0 = sp[0] + '.0'
        cl = bad[c0]['classes']; cl[0] = dict(cl[0], n=cl[0]['n'] + 1)
        try:
            tc.replay(root, bad, results, partial=True); print('FAIL negative control accepted', tgt); ok = False
        except AssertionError:
            pass
    print('PASS %-16s nodes %3d leaves %3d open %2d provenance checked %3d' % (tgt, len(nodes), len(leaves), len(openn), nprov))
print('ALL PASS' if ok else 'FAILURES')
