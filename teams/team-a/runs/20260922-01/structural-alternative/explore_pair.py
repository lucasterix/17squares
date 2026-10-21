"""Does Lemma W close the pinned + phase-order relaxation (refuted endpoint-phase
route)?  Exploration: shift the PAIR-WITNESS squares symmetrically towards the
centre by a rational delta and test, EXACTLY, (a) containment, (b) disjoint
interiors (SAT), (c) all individual pinned conditions for r=3 and kappa = 1 on
(d,cut), 2 on (cut,s), cut=(s+d)/2, evaluated on the phase pieces, (d) Theorem X
(windows + sums on X4, sums on X3, windows + sums on Y4), (e) the classical
joint row budget at y=59/20 (family-C / master atom).  Every decision is exact.
A shift for which (a)-(d) pass and (e) fails is an exact example that W + pinned
+ phase order still admits a witness, i.e. W does not revive the phase-only
barrier.  Replay: /opt/homebrew/bin/python3 explore_pair.py -> explore_pair.json
"""
from fractions import Fraction as F
import json, os
import struct_lemma as S

HERE = os.path.dirname(os.path.abspath(__file__))
V, GAMMA = S.V, S.GAMMA
off = S.Scale(F(3937, 4000))
s, d = off.s, off.d
cut = (s + d) / 2
breaks = [d, cut, s]
r = 3
C = off.C
B = off.B


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def rect(x, y):
    return [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])]


def separated(P, Q, axes):
    """max over axes of the projection gap; >= 0 iff the open convex sets are disjoint
    (SAT over the edge normals of both polygons is an iff for convex polygons)."""
    best = None
    for n in axes:
        p = [dot(t, n) for t in P]
        q = [dot(t, n) for t in Q]
        g = max(min(q) - max(p), min(p) - max(q))
        best = g if best is None else max(best, g)
    return best


def pinned_rectangles():
    """open rectangles that int Q_j must avoid: full-column pieces x B_i, and B_i x C_l (l != r)."""
    rects = []
    for lo, hi, kap in S.kappa_pieces(off, breaks):
        for k in range(4):
            if k != kap:
                for Bi in B:
                    rects.append(("col", k, (k * s + lo, k * s + hi), Bi))
    for l in range(4):
        if l != r:
            for Bi in B:
                rects.append(("row", l, Bi, C[l]))
    return rects


def test_pair(delta):
    u1 = (F(21, 29), F(20, 29))
    z1 = (F(4556719, 3364000) + delta, F(112277907, 33640000))
    u2 = (u1[0], -u1[1])
    z2 = (V - z1[0], z1[1])
    P1, P2 = S.vertices(z1, u1), S.vertices(z2, u2)
    res = {"delta": str(delta)}
    res["contained"] = all(0 <= t <= V for P in (P1, P2) for p in P for t in p)
    axes = [(F(1), F(0)), (F(0), F(1)), u1, (-u1[1], u1[0]), u2, (-u2[1], u2[0])]
    res["disjoint_gap"] = str(separated(P1, P2, axes))
    res["disjoint"] = separated(P1, P2, axes) >= 0
    worst = None
    for name, idx, X, Y in pinned_rectangles():
        R = rect(X, Y)
        for j, P in enumerate((P1, P2)):
            g = separated(P, R, [(F(1), F(0)), (F(0), F(1))] + axes[2 + 2 * j: 4 + 2 * j])
            if worst is None or g < worst[0]:
                worst = (g, name, idx, j + 1)
    res["pinned_min_gap"] = str(worst[0])
    res["pinned_ok"] = worst[0] >= 0
    res["pinned_worst"] = [worst[1], worst[2], "Q%d" % worst[3]]
    rep = S.analyse(off, r, breaks, [{"z": z1, "u": u1}, {"z": z2, "u": u2}], "shifted pair")
    res["theorem_X_ok"] = rep["satisfies_theorem_X"]
    res["A_x_violation"] = [sq["violation_length_x"] for sq in rep["squares"]]
    res["A_y_violation"] = [sq["violation_length_y"] for sq in rep["squares"]]
    res["failing_budget_checks"] = [c for c in rep["budget_checks"] if not c["ok"]]
    y = F(59, 20)
    tot = S.chord_len(P1, 1, y) + S.chord_len(P2, 1, y)
    res["joint_row_C2_sum_at_59_20"] = str(tot)
    res["joint_row_C2_excess"] = str(tot - GAMMA)
    return res


def main():
    out = []
    for delta in [F(0), F(1, 200), F(1, 100), F(3, 200), F(1, 50), F(1, 40), F(3, 100), F(1, 25)]:
        out.append(test_pair(delta))
        t = out[-1]
        print(f"delta={float(delta):.4f} contained={t['contained']} disjoint={t['disjoint']} pinned_ok={t['pinned_ok']} "
              f"(min gap {float(F(t['pinned_min_gap'])):.5f} {t['pinned_worst']}) thmX={t['theorem_X_ok']} "
              f"Ax_viol={[float(F(v)) for v in t['A_x_violation']]} Ay_viol={[float(F(v)) for v in t['A_y_violation']]} "
              f"rowC2 excess={float(F(t['joint_row_C2_excess'])):.4f}")
    with open(os.path.join(HERE, "explore_pair.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
