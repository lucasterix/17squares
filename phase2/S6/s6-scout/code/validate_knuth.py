"""FLOAT estimator validation for the FULL-RING cost probes: Knuth estimate (knuth3, strong branching) versus the
complete tree (bb_ring_dfs3.dfs3_run, same node test and branching rule) for pattern P0123:B at container sides L
below V, where complete trees are affordable.  Ratio estimate/exact per L (and per seed) is the validation number.
Stops increasing L once a complete tree exceeds the node or CPU cap.
Usage: validate_knuth.py OUT.jsonl pattern L1,L2,... dives node_cap cpu_cap_per_tree
"""
import sys, os, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bb_ring_proto import K
from bb_ring_loc import init_box, setup
from bb_ring_loc3 import knuth3
from bb_ring_dfs3 import dfs3_run, SMAX


def complete_tree(L, eta, pattern, eps, node_cap, cpu_cap):
    Px, Py, na, wm = setup(L, eta, pattern)
    stack = np.empty((SMAX, K, 6))
    stack[0] = init_box(L, Px, Py, na)
    sp = 1
    counts = np.zeros(3, np.int64)
    t0 = time.process_time()
    while sp > 0 and counts[0] < node_cap and time.process_time() - t0 < cpu_cap:
        sp = dfs3_run(stack, sp, L, node_cap, eps, 1e-12, Px, Py, na, wm, counts)
    return dict(nodes=int(counts[0]), unresolved=int(counts[1]), complete=bool(sp == 0),
                cpu_s=round(time.process_time() - t0, 1))


def main():
    out, pattern, Ls, dives, node_cap, cpu_cap = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), \
        int(float(sys.argv[5])), float(sys.argv[6])
    eta, eps = 0.01, 1e-3
    f = open(out, 'a')
    for Ls_ in Ls.split(','):
        L = float(Ls_)
        Px, Py, na, wm = setup(L, eta, pattern)
        t0 = time.process_time()
        ests = []
        for seed in (777, 778, 779):
            est, ures, maxd = knuth3(L, dives, eps, 1e-12, Px, Py, na, wm, seed)
            ests.append(float(est.mean()))
        tk = time.process_time() - t0
        ct = complete_tree(L, eta, pattern, eps, node_cap, cpu_cap)
        rec = dict(pattern=pattern, L=L, dives=dives, knuth_means=[round(e, 1) for e in ests],
                   knuth_log10=[round(float(np.log10(e)), 3) for e in ests], knuth_cpu_s=round(tk, 1), **ct)
        if ct['complete'] and ct['nodes'] > 0:
            rec['ratio_est_over_exact'] = [round(e / ct['nodes'], 3) for e in ests]
        f.write(json.dumps(rec) + '\n')
        f.flush()
        print(rec, flush=True)
        if not ct['complete']:
            break
    f.close()


if __name__ == '__main__':
    main()
