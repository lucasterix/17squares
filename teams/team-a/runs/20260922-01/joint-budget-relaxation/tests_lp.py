"""Sanity tests for joint_lp.py: LP solver vs brute force, and regression configurations."""
import random
from fractions import Fraction as Fr
import joint_lp as J

# 1. LP solver vs. brute force (Fourier-Motzkin free check via vertex enumeration in 2D)
random.seed(1)
def brute_feasible(rows, boxes):
    # 2 variables: check all vertices of the arrangement (pairwise intersections + box corners)
    lines = [(c, r) for c, r in rows] + [([Fr(1), Fr(0)], boxes[0][1]), ([Fr(-1), Fr(0)], -boxes[0][0]),
                                          ([Fr(0), Fr(1)], boxes[1][1]), ([Fr(0), Fr(-1)], -boxes[1][0])]
    pts = []
    for i in range(len(lines)):
        for k in range(i + 1, len(lines)):
            (a1, b1), r1 = lines[i][0], lines[i][1]
            (a2, b2), r2 = lines[k][0], lines[k][1]
            det = a1 * b2 - a2 * b1
            if det == 0: continue
            x = (r1 * b2 - r2 * b1) / det; y = (a1 * r2 - a2 * r1) / det
            pts.append((x, y))
    for x, y in pts:
        if all(a * x + b * y <= r for (a, b), r in lines):
            return True
    return False
nfeas = ninf = 0
for trial in range(300):
    rows = [([Fr(random.randint(-5, 5)), Fr(random.randint(-5, 5))], Fr(random.randint(-6, 8), random.randint(1, 3))) for _ in range(random.randint(1, 6))]
    boxes = [(Fr(-2), Fr(3)), (Fr(-1), Fr(2))]
    res = J.lp_feasible(rows, boxes)
    bf = brute_feasible(rows, boxes)
    assert res.feasible == bf, (rows, res.feasible, bf)
    if res.feasible: nfeas += 1
    else:
        ninf += 1
        assert J.verify_farkas(rows, boxes, res.farkas)
print("LP vs brute force: OK", nfeas, "feasible,", ninf, "infeasible (all Farkas verified)")

# 2. PAIR-WITNESS tilts, switch type r=3: must be FEASIBLE (it satisfies every single-square
#    atom and disjointness; it fails only a row sum, which is not modelled here)
m = Fr(2, 5)                     # frame (21/29, 20/29): m = sn/(1+c) = (20/29)/(50/29)
assert J.c_of(m) == Fr(21, 29) and J.a_of(m) == Fr(20, 29)
tp = J.make_type("switch", r=3)
out, st = J.decide(tp, J.Tilt(1, m, m), J.Tilt(-1, m, m))
print("switch r=3 at PAIR-WITNESS tilts:", out[0], st, out[1] if out[0]=='feasible' else '')
# check the actual PAIR-WITNESS point satisfies our linear system: evaluate constraints at it
zc_pt = [Fr(4556719, 3364000), Fr(112277907, 33640000), J.V - Fr(4556719, 3364000), Fr(112277907, 33640000), (J.S + J.D) / 2]
boxes = J.var_boxes(tp, J.Tilt(1, m, m), J.Tilt(-1, m, m))
zc, dboxes = J.centred(boxes)
always, disj = J.build_all(tp, J.Tilt(1, m, m), J.Tilt(-1, m, m), zc)
delta = [p - c for p, c in zip(zc_pt, zc)]
def holds(L):
    coefs, rhs = L.linearize(dboxes)
    return sum(c * dl for c, dl in zip(coefs, delta)) <= rhs
assert all(holds(L) for L in always), [L.name for L in always if not holds(L)]
for dname, options in disj:
    sat = [lab for lab, lins in options if all(holds(L) for L in lins)]
    assert sat, dname
    print("  ", dname, "satisfied by", sat)

# 3. N1 tilts, const k=1 r=3: N1 violates fat containment of Q2 -> must the system be infeasible? Not
#    necessarily (other positions may exist); just report.
m1, m2 = Fr(2, 7), Fr(348, 841)
assert (J.c_of(m1), J.a_of(m1)) == (Fr(45, 53), Fr(28, 53)) and (J.c_of(m2), J.a_of(m2)) == (Fr(697, 985), Fr(696, 985))
tp = J.make_type("const", k=1, r=3)
out, st = J.decide(tp, J.Tilt(1, m1, m1), J.Tilt(1, m2, m2))
print("const k=1 r=3 at N1 tilts:", out[0], st)
# 4. two near-45-degree squares, interior cell: expect infeasible (two-diamond lemma analogue)
tp = J.make_type("const", k=1, r=1)
out, st = J.decide(tp, J.Tilt(1, m2, m2), J.Tilt(1, m2, m2))
print("const k=1 r=1 at ~45/~45:", out[0], st)
out, st = J.decide(tp, J.Tilt(1, m2, m2), J.Tilt(-1, m2, m2))
print("const k=1 r=1 at ~45/~-45:", out[0], st)
