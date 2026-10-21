"""c13_map.py -- consequences of the certified band-area table for the regime R-C
(family A-13, worker thirteen-core; THIRTEEN.txt Sections 3 and 5).

Input: area_cert.json (certified intervals [lo, hi] (degrees; lo = 'delta' is 1/64 rad)
with mu_cert: mu(t) >= mu_cert on the interval) and c13_tables.json.

Definitions (exact rationals):
  Mbar(b) = min { mu_cert(I) : I an interval with lo(I) < b }   for 1/64 rad < b <= 20,
  Mbar(b) = 0 for b > 20.
Every t in (1/64 rad, b] lies in an interval I with lo(I) < t <= b, so mu(t) >= Mbar(b).

Area budget in R-C (THIRTEEN.txt Cor. 3.3): mu(t1)+mu(t2)+mu(t3)+mu(t4) <= 3.  Hence the
closed orthant {t_i <= b_i, i = 1..4} (inside R-C) is empty whenever
  Mbar(b1) + Mbar(b2) + Mbar(b3) + Mbar(b4) > 3.
Second input: area_cert_w.json (edge-heavy weight, THIRTEEN.txt Theorem 3.6): contiguous intervals
from 1/64 rad to 11.18 deg with mu_W >= 7501/10000 > 3/4.
Outputs (c13_map.json):
  theta_star : max of the uniform-weight value (largest b on the 0.01 grid with 4 Mbar(b) > 3)
               and the edge-weight value 11.18 (so t1 > theta_star in R-C);
  AB_rows    : for (b2, b3, b4) on a grid, the largest b1 (0.01 grid) with the sum > 3;
  AB_implies : for T on a grid, the largest y (0.01 grid) such that t1 <= T forces
               t2 > y, t3 > y, t4 > y respectively (sums Mbar(T)+3Mbar(y), 2Mbar(T)+2Mbar(y),
               3Mbar(T)+Mbar(y) > 3);
  controls   : E1 (k = 7, not in R-C) and the general budget sum_17 mu <= 16 on E1's tilts,
               the 4x4 axis grid (equality 16 = 16), and the uniform corner 8.28^4 of RP4.

Replay: /opt/homebrew/bin/python3 c13_map.py   -> last line C13_MAP PASS
"""
import json
import os
import sys
from fractions import Fraction as F

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from k13 import DELTA_RAD, PI_HI  # noqa: E402

STEP = F(1, 100)
# 1/64 rad in degrees is < 0.8953 (180/(64 pi) with pi > PI_LO); any b > 0.8953 is > 1/64 rad.
DELTA_DEG_HI = F(8953, 10000)
assert DELTA_RAD * 180 / F(314159, 100000) < DELTA_DEG_HI


def load_intervals():
    rows = json.load(open(os.path.join(here, "area_cert.json")))
    out = []
    for r in rows:
        assert r["ok"]
        lo = F(0) if r["lo"] == "delta" else F(r["lo"])      # 'delta': interval starts at 1/64 rad
        out.append((lo, F(r["hi"]), F(r["mu_cert"])))
    out.sort()
    # coverage check: consecutive intervals share endpoints, first starts at 1/64 rad, last ends at 20
    assert rows[0]["lo"] == "delta"
    for (a0, b0, _), (a1, b1, _) in zip(out, out[1:]):
        assert b0 == a1, (b0, a1)
    assert out[-1][1] == 20
    return out


INTS = None
LOS = None
PREF = None


def Mbar(b):
    """nonincreasing step function; prefix minima over intervals sorted by lo."""
    import bisect
    b = F(b)
    if b > 20:
        return F(0)
    i = bisect.bisect_left(LOS, b)       # number of intervals with lo < b
    assert i >= 1
    return PREF[i - 1]


def grid_max(pred, lo, hi):
    """largest lo + n*STEP <= hi with pred true; pred is monotone (true then false) because
    Mbar is nonincreasing; bisection on the grid, result re-checked."""
    if not pred(lo):
        return None
    n_hi = int((hi - lo) / STEP)
    if pred(lo + n_hi * STEP):
        return lo + n_hi * STEP
    a, b = 0, n_hi
    while b - a > 1:
        m = (a + b) // 2
        if pred(lo + m * STEP):
            a = m
        else:
            b = m
    x = lo + a * STEP
    assert pred(x) and not pred(x + STEP)
    return x


def main():
    global INTS, LOS, PREF
    INTS = load_intervals()
    LOS = [lo for lo, hi, mu in INTS]
    PREF = []
    cur = None
    for lo, hi, mu in INTS:
        cur = mu if cur is None else min(cur, mu)
        PREF.append(cur)
    out = {}
    # theta_star from the uniform band weight (area_cert.json)
    th = grid_max(lambda b: 4 * Mbar(b) > 3, F(1), F(20))
    out["theta_star_uniform_weight"] = str(th)
    assert 4 * Mbar(th) > 3 and not 4 * Mbar(th + STEP) > 3
    # theta_star from the edge-heavy weight (area_cert_w.json, Theorem 3.6): contiguous intervals
    # from 1/64 rad, each certified mu_W >= 7501/10000 > 3/4
    wres = json.load(open(os.path.join(here, "area_cert_w.json")))
    assert F(wres["target"]) * 4 > 3
    ivs = wres["results"]
    assert ivs[0]["lo"] == "delta" and all(r["ok"] for r in ivs)
    for r0, r1 in zip(ivs, ivs[1:]):
        assert F(r0["hi"]) == F(r1["lo"])
    thw = F(ivs[-1]["hi"])
    assert thw == F(wres["certified_up_to_deg"])
    out["theta_star_edge_weight"] = str(thw)
    th_final = max(th, thw)
    out["theta_star"] = str(th_final)
    # AB rows
    rows = []
    grid = [F(x) for x in ["1", "2", "3", "4", "5", "6", "6.5", "7", "7.5", "8", "8.28", "8.5", "9", "9.5", "10",
                           "10.5", "11", "12"]]
    for b2 in grid:
        for b3 in grid:
            if b3 > b2:
                continue
            for b4 in grid:
                if b4 > b3:
                    continue
                if b4 not in (b3, F(1), F(3), F(6)) and b4 != b3:
                    continue
                base = Mbar(b2) + Mbar(b3) + Mbar(b4)
                B1 = grid_max(lambda b: Mbar(b) + base > 3, b2, F(25))
                if B1 is not None:
                    rows.append({"t2_max": str(b2), "t3_max": str(b3), "t4_max": str(b4),
                                 "t1_excluded_up_to": str(B1)})
    out["AB_rows"] = rows
    # implications
    imp = []
    for T in [F(x) for x in ["10", "11", "11.5", "12", "12.5", "13", "14", "15", "16", "18", "20"]]:
        mT = Mbar(T)
        y2 = grid_max(lambda y: mT + 3 * Mbar(y) > 3, F(1), T)
        y3 = grid_max(lambda y: 2 * mT + 2 * Mbar(y) > 3, F(1), T)
        y4 = grid_max(lambda y: 3 * mT + Mbar(y) > 3, F(1), T)
        def fmt(y):
            if T <= th_final:
                return "EMPTY"                         # t1 <= T is impossible (theta_star)
            if y is None:
                return None
            return "EMPTY" if y >= T else str(y)      # y = T: the whole slice t1 <= T is empty
        imp.append({"t1_max": str(T), "Mbar(T)": str(mT), "t2_gt": fmt(y2), "t3_gt": fmt(y3),
                    "t4_gt": fmt(y4)})
    out["AB_implies"] = imp
    # by-products outside R-C (remarks only; same budget, Theorem 3.2):
    #   squares of tilt <= 1/64 rad have mu >= 1, so with k tilted squares of tilt <= T:
    #   (17 - k) + k * Mbar(T) > 16  <=>  k (1 - Mbar(T)) < 1  excludes the configuration.
    byp = {}
    byp["R-A: 2 Mbar(t1) > 1 excluded, t1 > "] = str(grid_max(lambda b: 2 * Mbar(b) > 1, F(1), F(20)))
    byp["R-B: 3 Mbar(t1) > 2 excluded, t1 > "] = str(grid_max(lambda b: 3 * Mbar(b) > 2, F(1), F(20)))
    for T in ["7.82", "8.17", "8.28"]:
        mT = Mbar(F(T))
        kmax = max(k for k in range(1, 18) if k * (1 - mT) < 1)
        byp["all tilts <= %s: excluded for k = n(1/64 rad) <= " % T] = kmax
        byp["Mbar(%s)" % T] = str(mT)
    out["byproducts_outside_RC"] = byp
    # controls (sanity, not proofs)
    ctrl = {}
    # E1: 10 tilts 0, one ~36.624, six ~39.805 degrees: k = 7, so E1 is not in R-C.
    e1_sum = 10 * 1 + Mbar(F("36.6")) + 6 * Mbar(F("39.8"))
    ctrl["E1_general_budget_sum_lower"] = str(e1_sum)
    ctrl["E1_general_budget_ok"] = e1_sum <= 16
    ctrl["grid_4x4_sum"] = 16
    ctrl["RP4_corner_8.28^4_sum"] = str(4 * Mbar(F("8.28")))
    ctrl["RP4_corner_excluded_by_AB"] = 4 * Mbar(F("8.28")) > 3
    assert ctrl["E1_general_budget_ok"]
    out["controls"] = ctrl
    # certified step function (compact)
    out["mu_cert_intervals"] = [[str(a) if a else "1/64 rad", str(b), str(m)] for a, b, m in INTS]
    json.dump(out, open(os.path.join(here, "c13_map.json"), "w"), indent=1)
    print("theta_star uniform weight:", th, " Mbar:", float(Mbar(th)))
    print("theta_star edge weight   :", thw)
    print("theta_star (t1 > theta_star in R-C):", th_final)
    for r in imp:
        print("t1 <=", r["t1_max"], "=> t2 >", r["t2_gt"], ", t3 >", r["t3_gt"], ", t4 >", r["t4_gt"])
    print("AB rows:", len(rows))
    print("by-products (remarks):", byp)
    print("controls:", ctrl)
    print("C13_MAP PASS")


if __name__ == "__main__":
    main()
