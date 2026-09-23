"""Auditor's own exact checks for Lemma 6 / Lemma 6* / Theorem A / Corollary A1 (TEAM-A-R02-CORE-CORNER).

Usage (from this directory): /opt/homebrew/bin/python3 xtheorem_a.py out/xtheorem_a.json
Part 1 (proof arithmetic, exact): identities V/2 = 2s + d/2 = 2 + gamma/2, 2+gamma-2s = 2s+d-2 = (gamma+d)/2,
  (gamma+d)^2 < 2, the rho conditions used in Corollary A1 for rho = 1/10 and rho = 0, and the angle roundings
  (d - 1/5)/sqrt2 > sin(22.3 deg), d/sqrt2 > sin(31.4 deg) with rigorous rational bounds.
Part 2 (consistency tests of Lemma 6*, sampling, NOT a proof): random exact rational squares, all four reflections,
  random lines X, Y inside the admissible ranges and random windows ylo', xhi' satisfying (H1')-(H4') and the width
  inequality; the conclusion (int Q' meets one of the two open segments) is checked exactly.  Negative control:
  instances with width sum >= 1 where the conclusion fails exist (the inequality is load-bearing).
Part 3 (consistency tests of Corollary A1, sampling): random exact squares of the family (rho = 1/10 and rho = 0)
  satisfy (i)-(iii) exactly (xpoint.ta_point), for r = 1 and, reflected, r = 2.
Expected last line: XTHEOREM_A PASSED
"""
import json
import random
import sys
from fractions import Fraction as Fr

import xk
import xpoint as xp
from xk import V, G, S, D_, C, B


def sin_upper(x):
    return x - x ** 3 / 6 + x ** 5 / 120          # valid upper bound for x >= 0


def rational_unit(rng, lo_ang=0.0, hi_ang=1.5707):
    """random rational unit vector (c, g) with c, g > 0 via t = tan(a/2)."""
    import math
    a = rng.uniform(lo_ang, hi_ang)
    t = Fr(math.tan(a / 2)).limit_denominator(10 ** 6)
    return xk.normal(t)


def part1():
    res = {}
    res["V/2 = 2s + d/2 = 2 + gamma/2"] = V / 2 == 2 * S + D_ / 2 == 2 + G / 2
    res["2+gamma-2s = 2s+d-2 = (gamma+d)/2"] = (2 + G - 2 * S) == (2 * S + D_ - 2) == (G + D_) / 2
    res["(gamma+d)^2 < 2"] = (G + D_) ** 2 < 2
    res["Lemma 6 width bound (xhi-X)^2+(Y-ylo)^2 = (gamma+d)^2/2 < 1"] = (
        (2 + G - 2 * S) ** 2 + (2 * S + D_ - 2) ** 2 == (G + D_) ** 2 / 2 < 1)
    for rho in (Fr(1, 10), Fr(0)):
        res["rho=%s: rho < (1-d)/2" % rho] = rho < (1 - D_) / 2
        res["rho=%s: rho < gamma/2 (H3 upper end > 2)" % rho] = rho < G / 2
        res["rho=%s: V/2+rho < 2+gamma (H4)" % rho] = V / 2 + rho < 2 + G
        res["rho=%s: V/2-rho > s+d and V/2+rho < 3s (i)" % rho] = V / 2 - rho > S + D_ and V / 2 + rho < 3 * S
        res["rho=%s: d/2 + rho < 1/2 (interior points)" % rho] = D_ / 2 + rho < Fr(1, 2)
        res["rho=%s: d - 2 rho > 0" % rho] = D_ - 2 * rho > 0
    pi_hi = Fr(355, 113)
    r2_hi = Fr(14143, 10000)
    assert r2_hi ** 2 > 2
    a1 = Fr(223, 10) * pi_hi / 180
    a2 = Fr(314, 10) * pi_hi / 180
    res["sin(22.3 deg) < (d - 1/5)/sqrt2"] = sin_upper(a1) < (D_ - Fr(1, 5)) / r2_hi
    res["sin(31.4 deg) < d/sqrt2"] = sin_upper(a2) < D_ / r2_hi
    # monotonicity of the Taylor polynomial on [0, 0.6] (derivative 1 - x^2/2 + x^4/24 > 0)
    res["Taylor bound increasing on [0, 0.6]"] = 1 - Fr(36, 100) / 2 > 0
    return res


def lemma6star_conclusion(K, sx, sy, X, Y, ylo, xhi):
    """int Q' meets {X'} x (ylo - (1-gamma), ylo) or (xhi, xhi + 1 - gamma) x {Y'} (primed coordinates)."""
    vc = xp.open_vchord(K, sx * X)
    hit1 = False
    if vc is not None:
        lo, hi = (vc[0], vc[1]) if sy == 1 else (-vc[1], -vc[0])
        hit1 = lo < ylo and hi > ylo - (1 - G)
    hc = xp.open_hchord(K, sy * Y)
    hit2 = False
    if hc is not None:
        lo, hi = (hc[0], hc[1]) if sx == 1 else (-hc[1], -hc[0])
        hit2 = lo < xhi + 1 - G and hi > xhi
    return hit1 or hit2


def part2(rng, n=4000):
    tested = passed = neg = 0
    for _ in range(n):
        c, g = rational_unit(rng, 0.02, 1.55)
        K = (Fr(rng.randrange(0, 5000), 1000), Fr(rng.randrange(0, 5000), 1000), c, g, xk.HALF)
        sx, sy = rng.choice((1, -1)), rng.choice((1, -1))
        cp, gp = (c, g) if sx == sy else (g, c)
        xc, yc = sx * K[0], sy * K[1]
        w = cp + gp
        # X' in (xc - w/2, xc + (g'-c')/2], Y' in [yc + (g'-c')/2, yc + w/2)
        lo, hi = xc - w / 2, xc + (gp - cp) / 2
        X = lo + (hi - lo) * Fr(rng.randrange(1, 1001), 1000)
        lo2, hi2 = yc + (gp - cp) / 2, yc + w / 2
        Y = lo2 + (hi2 - lo2) * Fr(rng.randrange(0, 1000), 1000)
        vc = xp.open_vchord(K, sx * X)
        hc = xp.open_hchord(K, sy * Y)
        if vc is None or hc is None:
            continue
        up = vc[1] if sy == 1 else -vc[0]
        left = hc[0] if sx == 1 else -hc[1]
        ylo = up - Fr(rng.randrange(1, 800), 1000)
        xhi = left + Fr(rng.randrange(1, 800), 1000)
        if not xp.lemma6star_point(K, sx, sy, X, Y, ylo, xhi):
            # width sum >= 1: negative-control candidate (conclusion may fail)
            if (xhi - X) ** 2 + (Y - ylo) ** 2 >= 1 and not lemma6star_conclusion(K, sx, sy, X, Y, ylo, xhi):
                neg += 1
            continue
        tested += 1
        if lemma6star_conclusion(K, sx, sy, X, Y, ylo, xhi):
            passed += 1
    return {"tested": tested, "conclusion_holds": passed, "negative_controls_width>=1_conclusion_fails": neg}


def part3(rng, n=1500):
    out = {}
    for rho in (Fr(1, 10), Fr(0)):
        ok = tot = 0
        for _ in range(n):
            # |c - g| <= d - 2 rho : sample a near 45 deg
            while True:
                c, g = rational_unit(rng, 0.2, 1.37)
                if abs(c - g) <= D_ - 2 * rho:
                    break
            dx = rho * Fr(rng.randrange(-1000, 1001), 1000)
            dy = rho * Fr(rng.randrange(-1000, 1001), 1000)
            K = (V / 2 + dx, V / 2 + dy, c, g, xk.HALF)
            for r in (1, 2):
                tot += 1
                ok += bool(xp.ta_point(K, r))
        out["rho=%s" % rho] = {"samples": tot, "(i)-(iii) hold": ok}
    # NCORE_r1's diamond is in the rho = 0 family
    c, g = Fr(4059, 5741), Fr(4060, 5741)
    out["NCORE_r1 c-g"] = str(c - g)
    out["NCORE_r1 in family rho=0"] = abs(c - g) <= D_
    out["NCORE_r1 ta_point"] = xp.ta_point((V / 2, V / 2, c, g, xk.HALF), 1)
    return out


def main():
    rng = random.Random(20260923)
    p1 = part1()
    p2 = part2(rng)
    p3 = part3(rng)
    ok = all(p1.values())
    ok &= p2["tested"] > 500 and p2["conclusion_holds"] == p2["tested"] and p2["negative_controls_width>=1_conclusion_fails"] > 0
    ok &= all(v["samples"] == v["(i)-(iii) hold"] for k, v in p3.items() if k.startswith("rho"))
    ok &= p3["NCORE_r1 in family rho=0"] and p3["NCORE_r1 ta_point"]
    out = {"part1": {k: bool(v) for k, v in p1.items()}, "part2": p2, "part3": p3, "PASSED": bool(ok)}
    for k, v in p1.items():
        print(("OK   " if v else "FAIL ") + k)
    print("part2", p2)
    print("part3", p3)
    if len(sys.argv) > 1:
        json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
    print("XTHEOREM_A PASSED" if ok else "XTHEOREM_A FAILED")


if __name__ == "__main__":
    main()
