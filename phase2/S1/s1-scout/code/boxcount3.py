"""p2-s1-scout: node-count model with DIRECTION-DEPENDENT closure ratio (FLOAT model): alpha(c) = a7 in the soft cone
{c_phi7 > 0, c_phi7 >= frac*|c|_inf} (phi7 = last P13 coordinate), alpha(c) = a_other elsewhere (hscan_all data:
a_other >= 0.45; a7 = 0.25 at r = 0.025).  Longest-side bisection, central cube hc.  Usage: boxcount3.py"""
import numpy as np


def count(k, dstar, hc, a7, aoth, frac=0.5, cap=3_000_000):
    nodes = leaves = 0
    stack = [(np.zeros(k), np.full(k, dstar))]
    while stack:
        c, hv = stack.pop(); nodes += 1
        if nodes > cap:
            return None
        m = np.abs(c).max(); hmax = hv.max()
        if m + hmax <= hc + 1e-15:
            leaves += 1; continue
        # worst alpha over the box: soft cone if any point of the box can be in it (conservative: box meets cone)
        soft = (c[-1] + hv[-1] > 0) and (c[-1] + hv[-1] >= frac * max(m - hmax, 0.0))
        a = a7 if soft else aoth
        if hmax <= a * max(m - 0.0, 0.0):
            leaves += 1; continue
        j = int(np.argmax(hv))
        for s in (-0.5, 0.5):
            c2 = c.copy(); c2[j] += s * hv[j]; h2 = hv.copy(); h2[j] *= 0.5
            stack.append((c2, h2))
    return nodes, leaves


print("dstar  hc     a7    a_other  nodes   leaves")
for dstar in (0.03, 0.05):
    for a7 in (0.25, 0.2, 0.15, 0.1):
        for aoth in (0.45, 0.35):
            r = count(4, dstar, 0.009, a7, aoth)
            print("%.3f  0.009  %.2f  %.2f   %s" % (dstar, a7, aoth, "%d  %d" % r if r else ">3e6"), flush=True)
