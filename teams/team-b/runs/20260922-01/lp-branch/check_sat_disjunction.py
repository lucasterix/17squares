"""Exact sanity replay of Theorem 1 (SAT disjunction) of DERIVATION.tex.

The theorem is proved analytically; this script only tests it on many exact
rational instances, comparing two independent exact procedures:
  (a) 'some of the 8 branches  sigma*<e_k(theta_o), a_j-a_i> >= tau_ij  holds'
  (b) 'the Sutherland-Hodgman intersection polygon has zero area'
Instances include random positions, exactly touching positions (edge-edge,
corner-edge, corner-corner), parallel pairs (D = 0, 90 deg), identical squares
and positions perturbed by +-1/10^6 around touching.  Deterministic seed.

Replay:  python check_sat_disjunction.py
Expected last line:  SAT-DISJUNCTION CHECK PASS  (mismatches = 0)
"""
import random
from fractions import Fraction as Fr
from exact_core import (pyth, tau, branches, satisfied_branches, vertices,
                        interiors_intersect, e_vec)

rng = random.Random(20260922)


def rand_t():
    r = rng.random()
    if r < 0.15:
        return Fr(0)
    if r < 0.3:
        return Fr(rng.choice([1, -1]), rng.choice([2, 3, 4, 5, 7]))
    return Fr(rng.randint(-1000, 1000), 1000)


def plus90(t):
    # tan((theta+90deg)/2) = (t+1)/(1-t); avoid t = 1
    return (t + 1) / (1 - t) if t != 1 else None


def check(ai, ti, aj, tj, stats):
    ci, si = pyth(ti)
    cj, sj = pyth(tj)
    sat = bool(satisfied_branches(ai, ci, si, aj, cj, sj))
    clip = not interiors_intersect(vertices(ai, ci, si), vertices(aj, cj, sj))
    stats["n"] += 1
    stats["disjoint"] += clip
    if sat != clip:
        stats["bad"].append((ai, ti, aj, tj, sat, clip))


def main():
    stats = {"n": 0, "disjoint": 0, "bad": []}
    for it in range(6000):
        ti = rand_t()
        mode = it % 6
        if mode == 1:
            tj = ti                        # parallel
        elif mode == 2:
            tj = plus90(ti) if ti != 1 else Fr(0)   # parallel mod 90
        else:
            tj = rand_t()
        ai = (Fr(0), Fr(0))
        ci, si = pyth(ti)
        cj, sj = pyth(tj)
        if mode in (0, 1, 2) and it % 2 == 0:
            aj = (Fr(rng.randint(-2000, 2000), 1000), Fr(rng.randint(-2000, 2000), 1000))
        else:
            # exactly touching along a branch normal, with tangential shift
            o, k, sg, n = rng.choice(branches(ci, si, cj, sj))
            T = tau(ci, si, cj, sj)
            perp = (-n[1], n[0])
            sh = Fr(rng.randint(-1500, 1500), 1000)
            eps = rng.choice([Fr(0), Fr(0), Fr(1, 10**6), Fr(-1, 10**6)])
            aj = (n[0] * (T + eps) + perp[0] * sh, n[1] * (T + eps) + perp[1] * sh)
        check(ai, ti, aj, tj, stats)
    # identical squares and corner-corner contacts of axis squares
    check((Fr(0), Fr(0)), Fr(0), (Fr(0), Fr(0)), Fr(0), stats)
    check((Fr(0), Fr(0)), Fr(0), (Fr(1), Fr(1)), Fr(0), stats)
    check((Fr(0), Fr(0)), Fr(1, 3), (Fr(0), Fr(0)), Fr(-1, 3), stats)
    print("instances:", stats["n"], " disjoint:", stats["disjoint"],
          " overlapping:", stats["n"] - stats["disjoint"])
    if stats["bad"]:
        for b in stats["bad"][:5]:
            print("MISMATCH", b)
        print("SAT-DISJUNCTION CHECK FAIL  (mismatches = %d)" % len(stats["bad"]))
    else:
        print("SAT-DISJUNCTION CHECK PASS  (mismatches = 0)")


if __name__ == "__main__":
    main()
