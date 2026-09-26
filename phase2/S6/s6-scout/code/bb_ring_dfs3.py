"""FLOAT cost measurement (NOT a proof): complete depth-first B&B tree for one FULL-RING protrusion pattern with the
strong-branching rule of bb_ring_loc3 (same node test infeasible2 of bb_ring_loc2, same Goebel localisation), to
validate the Knuth estimates in runs/knuth_strong.txt against an actual node count.
Node accounting matches knuth3: every box that is tested counts as one node (including children pruned inside
strong_choice, which are counted when the split is taken).
Usage: bb_ring_dfs3.py L max_nodes eta pattern [eps] [cpu_cap_s]
"""
import sys, time, math
import numpy as np
from numba import njit
from bb_ring_proto import K
from bb_ring_loc import init_box, setup
from bb_ring_loc2 import infeasible2
from bb_ring_loc3 import strong_choice

SMAX = 600


@njit(cache=True)
def dfs3_run(stack, sp, L, max_nodes, eps, tol, Px, Py, na, wm, counts):
    # counts: [nodes, unresolved, maxdepth_proxy(sp)]
    steps = 0
    while sp > 0 and counts[0] < max_nodes and steps < 200000:
        steps += 1
        sp -= 1
        B = stack[sp].copy()
        counts[0] += 1
        if infeasible2(B, L, tol, Px, Py, na, wm):
            continue
        k, dd, ps, small = strong_choice(B, L, tol, Px, Py, na, wm, eps)
        if small:
            counts[1] += 1
            continue
        if ps == 2:
            counts[0] += 2
            continue
        mid = 0.5 * (B[k, 2 * dd] + B[k, 2 * dd + 1])
        C1 = B.copy(); C2 = B.copy()
        C1[k, 2 * dd + 1] = mid; C2[k, 2 * dd] = mid
        if ps == 0:
            counts[0] += 1
            if sp + 1 >= SMAX:
                counts[1] += 1
                continue
            stack[sp] = C2; sp += 1
        elif ps == 1:
            counts[0] += 1
            if sp + 1 >= SMAX:
                counts[1] += 1
                continue
            stack[sp] = C1; sp += 1
        else:
            if sp + 2 >= SMAX:
                counts[1] += 1
                continue
            stack[sp] = C1; sp += 1
            stack[sp] = C2; sp += 1
        if sp > counts[2]:
            counts[2] = sp
    return sp


def main():
    L = float(sys.argv[1]); max_nodes = int(float(sys.argv[2])); eta = float(sys.argv[3]); pattern = sys.argv[4]
    eps = float(sys.argv[5]) if len(sys.argv) > 5 else 1e-3
    cap = float(sys.argv[6]) if len(sys.argv) > 6 else 600.0
    Px, Py, na, wm = setup(L, eta, pattern)
    stack = np.empty((SMAX, K, 6))
    stack[0] = init_box(L, Px, Py, na)
    sp = 1
    counts = np.zeros(3, np.int64)
    t0 = time.process_time()
    last = t0
    while sp > 0 and counts[0] < max_nodes and time.process_time() - t0 < cap:
        sp = dfs3_run(stack, sp, L, max_nodes, eps, 1e-12, Px, Py, na, wm, counts)
        if time.process_time() - last > 60:
            last = time.process_time()
            print(dict(progress=True, nodes=int(counts[0]), unresolved=int(counts[1]), open=int(sp),
                       cpu_s=round(last - t0, 1)), flush=True)
    print(dict(mode='dfs3', L=L, pattern=pattern, eta=eta, eps=eps, nodes=int(counts[0]), unresolved=int(counts[1]),
               max_stack=int(counts[2]), open=int(sp), complete=bool(sp == 0),
               cpu_s=round(time.process_time() - t0, 1)), flush=True)


if __name__ == '__main__':
    main()
