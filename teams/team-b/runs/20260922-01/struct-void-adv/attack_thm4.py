"""Adversarial exact tests of Theorem 4's triangle accounting (TEAM-B-R01-VOIDBUDGET):
    void(U \\ T) >= |U \\ T| - sum_C min(beta, |Delta^- \\ T|) - c_tilt
with overlapping triangles, near-axis squares entering several triangles, and T a union of four
wall trapezoids of random heights.  The min term is dropped only for triangles met by no square.
Dense dropped configurations (attack_lemma3.drop_config).  Exact; TESTS, not proofs.

Replay: python teams/team-b/runs/20260922-01/struct-void-adv/attack_thm4.py
"""
import random
from fractions import Fraction as F
import attack_lemma3 as A3
from adv_geom import (tilt_SC, area, clip_convex, inter_area, meets_interior, corner_triangle,
                      shrunk_triangle)
from check_e1v import union_area, trapezoids, beta

rng = random.Random(4242)
A3.rng.seed(777)


def one(L, sq, heights):
    SC = [tilt_SC(P[1][0] - P[0][0], P[1][1] - P[0][1]) for P in sq]
    near = [64 * S <= C for S, C in SC]
    C_list = []
    for i, (S, C) in enumerate(SC):
        if (1 - C) > 0 and F(16, 4097) < (1 - C) ** 2:
            for ei in range(4):
                a, b, o = corner_triangle(sq[i], ei)
                D = list(shrunk_triangle(a, b, o))
                C_list.append((i, D, beta(S, C)))
    if not C_list:
        return None
    Ts = trapezoids(L, heights)
    U = [D for _, D, _ in C_list]
    aU = union_area(U)[0]
    aUT = sum(union_area(U, Tw)[0] for Tw in Ts)
    UmT = aU - aUT
    sub = F(0)
    multi = 0
    overl = 0
    for (i, D, bt) in C_list:
        met = [j for j in range(len(sq)) if j != i and meets_interior(sq[j], D)]
        if met:
            dmt = area(D) - sum(inter_area(D, Tw) for Tw in Ts)
            sub += min(bt, dmt)
    ctilt = F(0)
    cov = F(0)
    per_near_tris = []
    for j, P in enumerate(sq):
        pieces = [clip_convex(D, P) for D in U]
        c = union_area(pieces)[0] - sum(union_area(pieces, Tw)[0] for Tw in Ts)
        cov += c
        if not near[j]:
            ctilt += c
        else:
            per_near_tris.append(sum(1 for D in U if meets_interior(P, D)))
    multi = sum(1 for x in per_near_tris if x >= 2)
    dep = union_area(U)[1]
    void = UmT - cov
    bound = UmT - sub - ctilt
    return bound, void, multi, dep


def valley_config(L):
    """Tilted squares first (tilt 30-45 deg), then near-axis squares dropped into the valleys."""
    from adv_geom import rot_from_half_tan, square, interiors_disjoint
    placed = []
    seq = ['big'] * rng.randint(2, 4) + ['near'] * rng.randint(2, 5)
    for mode in seq:
        for _ in range(20):
            u = (F(rng.randint(270, 414), 1000) * rng.choice([1, -1]) if mode == 'big'
                 else F(rng.randint(-7, 7), 1000))
            c, s = rot_from_half_tan(u)
            Q0 = square(0, 0, c, s)
            wx = max(q[0] for q in Q0) - min(q[0] for q in Q0)
            cx = -min(q[0] for q in Q0) + (L - wx) * F(rng.randint(0, 1000), 1000)
            Q = [(q[0] + cx, q[1]) for q in Q0]
            lam = -min(q[1] for q in Q)
            for P in placed:
                lh = A3.lift_needed(P, Q)
                if lh is not None and lh > lam:
                    lam = lh
            Q = [(q[0], q[1] + lam) for q in Q]
            if max(q[1] for q in Q) <= L:
                assert all(interiors_disjoint(P, Q) for P in placed)
                placed.append(Q)
                break
    return placed


if __name__ == "__main__":
    fails = 0
    n = 0
    nmulti = 0
    ndep = 0
    minslack = None
    for it in range(120):
        L = F(rng.choice([3, 4]), 1) + F(rng.randint(0, 999), 1000)
        sq = A3.drop_config(L, rng.randint(5, 10), 'mix') if it < 60 else valley_config(L)
        heights = tuple(F(rng.randint(0, 70), 100) for _ in range(4))
        r = one(L, sq, heights)
        if r is None:
            continue
        bound, void, multi, dep = r
        n += 1
        nmulti += multi > 0
        ndep += dep >= 2
        if bound > void:
            fails += 1
            print("THEOREM 4 VIOLATION", it, float(bound), float(void))
        if minslack is None or void - bound < minslack:
            minslack = void - bound
    print(f"Theorem 4 triangle accounting: {n} exact configurations; with a near-axis square in >=2 "
          f"triangles: {nmulti}; with overlapping triangles: {ndep}; violations={fails}; "
          f"min slack {float(minslack):.5f}")
    print("VERDICT:", "PASS" if fails == 0 else "FAIL")
