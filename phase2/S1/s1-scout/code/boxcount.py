"""p2-s1-scout: node-count model for the S1.3 P-box B&B (FLOAT model, no geometry): a cube with centre c and
half-width h in P-space (dim k) closes iff h <= alpha * |c|_inf (alpha from hybrid2 scans); cubes inside the central
cube |p|_inf <= rc are handled by the central bootstrap.  Adaptive bisection of all coordinates.  Counts leaves."""
import sys, itertools
import numpy as np

def count(k, dstar, rc, alpha, maxdepth=14):
    leaves = 0; nodes = 0
    stack = [(np.zeros(k), dstar, 0)]
    while stack:
        c, h, d = stack.pop()
        nodes += 1
        m = np.abs(c).max()
        if m + h <= rc + 1e-15:      # inside central cube
            leaves += 1; continue
        if h <= alpha * m:
            leaves += 1; continue
        if d >= maxdepth:
            return None
        for s in itertools.product((-0.5, 0.5), repeat=k):
            stack.append((c + h * np.array(s), h / 2, d + 1))
    return leaves, nodes

for k in (2, 4, 5):
    for dstar in (0.05, 0.1):
        for alpha in (0.2, 0.3, 0.4):
            for rc in (0.00625, 0.003125):
                r = count(k, dstar, rc, alpha)
                print("dim %d  delta* %.3f  alpha %.2f  central %.5f : leaves %s nodes %s" % (k, dstar, alpha, rc, r[0] if r else None, r[1] if r else None), flush=True)
