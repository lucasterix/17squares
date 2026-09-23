"""c2check.py -- resolver's exact check of the 'C2 near-miss' witness.
Replay: /opt/homebrew/bin/python3 c2check.py   (expected last line: RESOLVER C2 CHECK OK)
Imports only rc2.py (this directory).  All decisions in Fraction."""
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc2 import S, D, G, V, SQRT2_LO, SQRT2_HI, frame, verts, section, width_f, evaluate, summary  # noqa

m2 = Fr(414211459, 10 ** 9)
Q1 = ((S + Fr(1, 2), S + Fr(1, 2)), (Fr(1), Fr(0)))
Q2 = ((Fr(2337800113, 10 ** 9), Fr(2337799887, 10 ** 9)), frame(m2, -1))
R_ROW, BREAKS = 1, (D, S, S)          # kappa == 1


def fat(sq, m):
    w, f = width_f(m)
    return w, f


def main(Q1=Q1, Q2=Q2, m2=m2, label="witness"):
    print(f"== {label}")
    w1, f1 = Fr(1), Fr(1)
    w2, f2 = width_f(m2)
    Dd = S + D
    lo_c, hi_c = S + D, 2 * S          # missing band C_1
    comp = (S, 2 * S + D)              # missing component (kappa == 1 column, r = 1 row)
    res = {}
    for j, (z, f) in ((1, (Q1[0], f1)), (2, (Q2[0], f2))):
        for ax in (0, 1):
            lo, hi = z[ax] - f / 2, z[ax] + f / 2
            meet = lo < hi_c and hi > lo_c
            overlap = min(hi, hi_c) - max(lo, lo_c)
            over = max(Fr(0), comp[0] - lo, hi - comp[1])
            res[(j, ax)] = (meet, overlap, over)
            print(f"Q{j} axis {ax}: fat ({float(lo):.9f},{float(hi):.9f}) meets C_1 {meet} "
                  f"overlap {float(overlap):.4e} overshoot beyond [s,2s+d] {float(over):.4e}")
    FmD = f1 + f2 - Dd
    print("F - D =", float(FmD))
    atoms = evaluate(Q1, Q2, R_ROW, BREAKS)
    tmax, tsum, big, bad = summary(atoms)
    print("atoms", len(atoms), "violated", len(bad))
    for a in bad:
        print("   ", a[0], f"{float(a[1]):.4e} {float(a[2]):.4e}")
    eta_lo = S + SQRT2_LO / 2 - 1 - G
    eta_hi = S + SQRT2_HI / 2 - 1 - G
    print(f"total(E_max) {float(tmax):.6e}  total(E_sum) {float(tsum):.6e}  max single {float(big):.4e}")
    print(f"2 eta in [{float(2 * eta_lo):.7f}, {float(2 * eta_hi):.7f}]")
    return res, FmD, tmax, tsum, big, bad, eta_lo


if __name__ == "__main__":
    res, FmD, tmax, tsum, big, bad, eta_lo = main()
    # (1) premise of C2 literally: both fat intervals meet the missing band C_1 in both axes
    assert all(res[k][0] for k in res)
    # (2) F > D
    assert FmD > 0
    # (3) total excess below 2 eta under either convention (bound uses the larger)
    assert 0 < max(tmax, tsum) < 2 * eta_lo
    assert tmax < Fr(72608, 10 ** 9) and tsum < Fr(86170, 10 ** 9)
    # (4) NOT an R configuration: direct generic-probe certificate, independent of the evaluator.
    #     Column C_2 = (2s+d, 3s) is full (kappa == 1 != 2).  Probe x0 just right of 2s+d:
    x0 = 2 * S + D + Fr(1, 10 ** 7)
    P2 = verts(*Q2)
    knots = {p[0] for p in P2} | {p[0] for p in verts(*Q1)}
    assert x0 not in knots and 2 * S + D < x0 < 3 * S
    lo, hi = section(P2, 0, x0)
    print("probe x0 = 2s+d+1e-7: Q2 chord length", float(hi - lo), " gamma", float(G))
    assert hi - lo > G      # a chord longer than g lies in no H_m => gap atom (R3) fails
    # (5) Q2's fat interval is not inside the missing component [s, 2s+d] (both axes)
    assert res[(2, 0)][2] > 0 and res[(2, 1)][2] > 0
    # (6) Q2's fat interval meets C_1 only marginally (< 1e-5 in each axis)
    assert res[(2, 0)][1] < Fr(1, 10 ** 5) and res[(2, 1)][1] < Fr(1, 10 ** 5)
    print("RESOLVER C2 CHECK OK")
