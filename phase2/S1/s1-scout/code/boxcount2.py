"""p2-s1-scout: node-count model for the S1.3 P-box B&B (FLOAT model, no geometry).
A box (centre c, half-widths hv) in P-space (dim k) closes iff max(hv) <= alpha(|c|_inf) * |c|_inf (alpha from
hscan_all.py), is discharged by the central bootstrap iff |c|_inf + max(hv) <= hc, else it is split in 2 along its
longest side ('longest-side bisection').  Counts processed nodes and leaves; the root is [-dstar, dstar]^k.
Usage: boxcount2.py (prints a table)"""
import sys
import numpy as np


def count(k, dstar, hc, alpha, cap=2_000_000):
    nodes = 0; leaves = 0; closed = 0
    stack = [(np.zeros(k), np.full(k, dstar))]
    while stack:
        c, hv = stack.pop()
        nodes += 1
        if nodes > cap:
            return None
        m = np.abs(c).max(); hmax = hv.max()
        if m + hmax <= hc + 1e-15:
            leaves += 1; continue
        a = alpha(m) if callable(alpha) else alpha
        if hmax <= a * m:
            leaves += 1; closed += 1; continue
        j = int(np.argmax(hv))
        for s in (-0.5, 0.5):
            c2 = c.copy(); c2[j] += s * hv[j]
            h2 = hv.copy(); h2[j] *= 0.5
            stack.append((c2, h2))
    return nodes, leaves, closed


if __name__ == "__main__":
    print("k  dstar   hc      alpha  nodes  closed-leaves")
    for k in (2, 3, 4, 5):
        for dstar in (0.03, 0.05):
            for hc in (0.009, 0.006):
                for alpha in (0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45):
                    r = count(k, dstar, hc, alpha)
                    print("%d  %.3f  %.4f  %.2f  %s  %s" % (k, dstar, hc, alpha, r[0] if r else ">2e6", r[2] if r else ""), flush=True)
