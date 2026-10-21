"""Exact replay for Lemma 6 / Theorem A / Corollary A1 (CORE_PLUS.md sec. 3).

Usage: /opt/homebrew/bin/python3 theorem_a_check.py [out/theorem_a.json]
Part 1 (the proof's arithmetic): every rational inequality used in the proofs of Lemma 6 and Corollary A1, and the
safe angle roundings (sin bounded by its Taylor polynomial, pi < 355/113, sqrt2 < 14143/10000).
Part 2 (consistency tests of the kernel, NOT part of the proof): exact rational samples of the Corollary-A1 family
(random Pythagorean frames and centres) must satisfy (i)-(iii), and Lemma 6's conclusion is verified directly on each.
Part 3 (controls): NCORE_r1 is in the family; PAIR-WITNESS, N1 and the s'-witness squares are not (they have r = 3);
the neighbouring crossings do not satisfy the lemma's width inequality.
Expected last line: THEOREM A CHECK PASSED
"""
import json
import os
import random
import sys
from fractions import Fraction as Fr

from cpx_exact import V, GAMMA, S, DD, IOTA, C, Sq, band_shadow, corner_lemma_left

HERE = os.path.dirname(os.path.abspath(__file__))
D = S + DD
PI_UP = Fr(355, 113)
SQRT2_UP = Fr(14143, 10000)
SQRT2_LO = Fr(14142, 10000)
assert SQRT2_UP ** 2 > 2 > SQRT2_LO ** 2
assert PI_UP > Fr(314159265, 100000000)   # 355/113 = 3.14159292... > pi (pi < 3.14159266)


def sin_up(x):
    """upper bound of sin x for 0 <= x <= 2 (alternating Taylor series, truncated after a positive term)."""
    return x - x ** 3 / 6 + x ** 5 / 120


def family_hyp(q, rho):
    """(i), (ii), (iii) of Theorem A for the square q, checked with the exact kernel."""
    ok2, d2 = corner_lemma_left(q)
    ok3, d3 = corner_lemma_left(q.reflect_x())
    sh = band_shadow(q, 0, C[1])
    x1 = q.z[0]
    ok1 = sh is not None and sh[0] < x1 < sh[1] and S + DD < x1 < 3 * S
    return ok1 and ok2 and ok3, (d2, d3)


def main():
    rep = {}
    # ---------- Part 1: arithmetic of the proofs ----------
    p1 = {}
    p1["V/2 = 2s + d/2 = 2 + gamma/2"] = (V / 2 == 2 * S + DD / 2 == 2 + GAMMA / 2)
    p1["2+gamma-2s = 2s+d-2 = (gamma+d)/2"] = (2 + GAMMA - 2 * S == 2 * S + DD - 2 == (GAMMA + DD) / 2)
    p1["(gamma+d)^2 < 2"] = (GAMMA + DD) ** 2 < 2
    p1["B_1=(1+gamma,2), B_2=(2+gamma,3) reflect into each other"] = (V - 2 == 2 + GAMMA and V - (1 + GAMMA) == 3)
    p1["2s+d-V/2 = V/2-2s = d/2"] = (2 * S + DD - V / 2 == V / 2 - 2 * S == DD / 2)
    for rho in (Fr(0), Fr(1, 10)):
        key = "rho=%s" % rho
        p1[key + ": rho < (1-d)/2"] = rho < (1 - DD) / 2
        p1[key + ": rho < gamma/2 (y1 > 2, x1 < 2+gamma)"] = rho < GAMMA / 2
        p1[key + ": rho < V/2-s-d = 3s-V/2"] = (rho < V / 2 - S - DD) and (V / 2 - S - DD == 3 * S - V / 2)
        p1[key + ": V/2+rho-1/2 < 2s"] = V / 2 + rho - Fr(1, 2) < 2 * S
        p1[key + ": V/2-rho+1/2 > s+d"] = V / 2 - rho + Fr(1, 2) > S + DD
        p1[key + ": d - 2 rho >= 0"] = DD - 2 * rho >= 0
    # angle glosses: |c - g| = sqrt2 |sin(pi/4 - a)|; claim sin(22.3 deg) <= (d - 1/5)/sqrt2, sin(31.4 deg) <= d/sqrt2
    x223 = Fr(223, 10) / 180 * PI_UP
    x314 = Fr(314, 10) / 180 * PI_UP
    p1["sin(22.3deg) < (d-1/5)/sqrt2  [tilt >= 22.7 deg, rho = 1/10]"] = sqrt2_mul(sin_up(x223)) <= DD - Fr(1, 5)
    p1["sin(31.4deg) < d/sqrt2        [tilt >= 13.6 deg, rho = 0]"] = sqrt2_mul(sin_up(x314)) <= DD
    # other crossings: the width inequality fails (bound > 1), e.g. X = 3s, windows [2,2+g] and [3,3+g]
    p1["neighbouring crossing: (3+gamma-3s)^2 + (2s+d-2)^2 > 1"] = (3 + GAMMA - 3 * S) ** 2 + (2 * S + DD - 2) ** 2 > 1
    p1["neighbouring crossing: (2+gamma-2s)^2 + (s+d-1)^2 > 1 (row gap [s,s+d])"] = \
        (2 + GAMMA - 2 * S) ** 2 + (S + DD - 1) ** 2 > 1
    rep["part1"] = {k: bool(v) for k, v in p1.items()}
    ok = all(p1.values())
    # ---------- Part 2: exact samples of the family ----------
    rng = random.Random(20260923)
    n_ok = 0
    n = 0
    worst_width = Fr(0)
    for rho in (Fr(0), Fr(1, 10)):
        cnt = 0
        while cnt < 1000:
            m = rng.randint(1, 400)
            k = rng.randint(1, 400)
            if m == k:
                continue
            c = Fr(m * m - k * k, m * m + k * k)
            g = Fr(2 * m * k, m * m + k * k)
            c, g = abs(c), abs(g)
            if abs(c - g) > DD - 2 * rho:
                continue
            dx = rho * Fr(rng.randint(-1000, 1000), 1000)
            dy = rho * Fr(rng.randint(-1000, 1000), 1000)
            # choose a frame u whose first-quadrant normal is (c, g): u = (c, g) itself
            q = Sq((V / 2 + dx, V / 2 + dy), (c, g))
            good, (d2, d3) = family_hyp(q, rho)
            n += 1
            cnt += 1
            if good:
                n_ok += 1
                worst_width = max(worst_width, d2["width_bound"], d3["width_bound"])
    rep["part2"] = {"samples": n, "hypotheses_hold_and_conclusion_verified": n_ok,
                    "max width bound seen": str(worst_width), "max width bound ~": float(worst_width)}
    ok &= (n_ok == n)
    # ---------- Part 3: controls ----------
    cands = os.path.join(HERE, "run01_copy", "cands")
    ctl = {}
    nc = json.load(open(os.path.join(cands, "NCORE_r1.json")))
    q = Sq(nc["Q1"]["z"], nc["Q1"]["u"])
    ctl["NCORE_r1 Q1 in family (rho=0)"] = (family_hyp(q, 0)[0] and q.z == (V / 2, V / 2)
                                             and abs(q.u[0] - q.u[1]) <= DD)
    for name in ("PAIRW_p.json", "N1_nop.json", "ALT_nop.json"):
        cd = json.load(open(os.path.join(cands, name)))
        for key in ("Q1", "Q2"):
            qq = Sq(cd[key]["z"], cd[key]["u"])
            inside = abs(qq.z[0] - V / 2) <= Fr(1, 10) and abs(qq.z[1] - V / 2) <= Fr(1, 10)
            ctl["%s %s (r=%s) not in the central family" % (name, key, cd["r"])] = not inside
    rep["part3"] = {k: bool(v) for k, v in ctl.items()}
    ok &= all(ctl.values())
    rep["PASSED"] = bool(ok)
    for part in ("part1", "part3"):
        for k, v in rep[part].items():
            print(("ok   " if v else "FAIL ") + k)
    print("samples:", rep["part2"])
    if len(sys.argv) > 1:
        json.dump(rep, open(sys.argv[1], "w"), indent=1)
    print("THEOREM A CHECK PASSED" if ok else "THEOREM A CHECK FAILED")


def sqrt2_mul(x):
    """an upper bound of sqrt2 * x for x >= 0"""
    return SQRT2_UP * x


if __name__ == "__main__":
    main()
