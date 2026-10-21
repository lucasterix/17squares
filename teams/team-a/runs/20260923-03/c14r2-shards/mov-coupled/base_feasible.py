"""base_feasible.py -- EXACT control: for each of this shard's patterns, the coupled base
system (the 14 core-centre variables in the verifier's W14 pattern boxes, plus every W2 chain
row ch:ax:a:b that the byte-identical verifier accepts) is FEASIBLE.  Chains only link the
same axis, so each axis is a difference system; feasibility is decided exactly by the
longest-path lower bounds (Bellman-Ford from the box lower ends) staying below the upper ends.
So no coupled certificate can come from a contradiction among the cores alone."""
import os, sys
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_verify as VV
SIS = [8, 111, 112, 120, 123, 155, 186]
keys = VV.moving_patterns()
sig0 = VV.sig0
ok_all = True
for si in SIS:
    st = VV.pattern_structure(keys[si])
    ks = sorted(st["cores"])
    res = []
    for i, ax in ((0, "x"), (1, "y")):
        o = 1 - i
        lo = {k: st["cores"][k][2 * i] for k in ks}
        hi = {k: st["cores"][k][2 * i + 1] for k in ks}
        edges = []
        for a in ks:
            for b in ks:
                if a == b:
                    continue
                A, B = st["cores"][a], st["cores"][b]
                if max(A[2 * o + 1], B[2 * o + 1]) - min(A[2 * o], B[2 * o]) <= VV.d and A[2 * i + 1] <= B[2 * i]:
                    edges.append((a, b))          # v_b >= v_a + sig0
        v = dict(lo)
        for _ in range(len(ks) + 1):
            ch = False
            for a, b in edges:
                if v[a] + sig0 > v[b]:
                    v[b] = v[a] + sig0; ch = True
            if not ch:
                break
        feas = (not ch) and all(v[k] <= hi[k] for k in ks)
        slack = min(hi[k] - v[k] for k in ks)
        res.append((ax, len(edges), feas, slack))
        ok_all &= feas
    print("si", si, " ".join(f"{ax}: {ne} chain rows, feasible={f}, min slack {float(sl):.6f}" for ax, ne, f, sl in res))
print("BASE FEASIBLE PASS" if ok_all else "BASE FEASIBLE FAIL")
