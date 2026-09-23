"""c13_tables.py -- certified exclusion tables for the regime R-C (family A-13).

R-C: packings at L <= V = 11689/2500 with exactly four tilts > 1/64 rad; the four
tilts are t1 >= t2 >= t3 >= t4 > 1/64 rad (degrees below).  Each printed row is
certified EXACTLY by one call of a c13_cert criterion at the stated corner; the
row then excludes the whole closed orthant below the corner (THIRTEEN.txt 2.0).
Grid searches (bisection on a 0.01-degree grid) are only a search device: every
reported threshold T is re-verified exactly (pred(T) true); the next grid value
T + 0.01 is also evaluated and recorded (it fails for every bisection-found
threshold: the reported value is the grid maximum).

Tables (keys of c13_tables.json):
  FC1      : t2 <= x (so t3 <= x)  and t1 <= T  excluded           [L0: FC1]
  T16      : t2 <= tau and t1 <= T16(tau) excluded                 [C14-M1PLUS, audited SOUND]
  T15NU    : t3 <= tau, t2 <= T2, t1 <= T1 excluded               [L0: Thm 2.2, own proof + TKPG]
  NUFF1    : t4 <= tau, t2 <= b2, t3 <= b3, t1 <= b1 excluded      [L0: Thm 2.3 = FF1 argument]
  NURP     : t2 <= b2, t3 <= b3 (t4 <= t3 free), t1 <= b1 excluded [L1: Thm 2.4, CONDITIONAL on RP4]
  NUFF1_RB : by-product for R-B (exactly three tilts > 1/64 rad): t_mid <= b2, t_min <= b3,
             t_max <= b1 excluded                                   [L0: Thm 2.3 with delta = 1/64 rad]

Replay: /opt/homebrew/bin/python3 c13_tables.py   -> last line C13_TABLES PASS
"""
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c13_cert import (D, DELTA, nurp_row, nuff1_row, t15nu_row, t16_row, m1plus_all,  # noqa: E402
                      fc1_row, grid_max)

STEP = F(1, 100)


def thr(pred, lo, hi=F(45)):
    """grid maximum with exact re-check; returns (T, next_fails) or (None, None)."""
    T = grid_max(pred, lo, hi, STEP)
    if T is None:
        return None, None
    assert pred(T)
    nxt = T + STEP
    nf = (nxt > hi) or (not pred(nxt))
    return T, nf


def s(x):
    return None if x is None else str(x)


def table_fc1():
    rows = []
    for x in ["2", "3", "4", "5", "5.5", "6", "6.5", "7", "7.25", "7.5", "7.75", "8", "8.28"]:
        xx = F(x)
        T, nf = thr(lambda T: fc1_row(D(T), D(xx), D(xx)), xx)
        rows.append({"t2_max": x, "t1_excluded_up_to": s(T), "next_grid_fails": nf})
    return rows


def table_t16():
    rows = []
    assert m1plus_all(F("1.28")) and not m1plus_all(F("1.29"))
    rows.append({"tau": "1.28", "T16": "45 (all)"})
    for x in ["1.30", "1.40", "1.50", "1.75", "2.00", "2.50", "3.00", "3.10", "3.20"]:
        tau = F(x)
        T, nf = thr(lambda T: t16_row(tau, D(T)), tau)
        rows.append({"tau": x, "T16": s(T), "next_grid_fails": nf})
    return rows


def table_t15nu():
    rows = []
    for x in ["1.00", "1.28", "1.50", "2.00", "2.50", "3.00", "3.50", "4.00"]:
        tau = F(x)
        for t2 in ["3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13"]:
            T2 = F(t2)
            if T2 < tau:
                continue
            T1, nf = thr(lambda T: t15nu_row(D(tau), D(T), D(T2))[0], T2)
            rows.append({"tau(t3<=)": x, "t2_max": t2, "t1_excluded_up_to": s(T1), "next_grid_fails": nf})
    return rows


def table_nuff1(delta_key, label, taus_b3=None):
    rows = []
    grid = ["3", "4", "5", "5.5", "6", "6.5", "7", "7.25", "7.5", "7.75", "8", "8.1", "8.2", "8.28"]
    for b2 in grid:
        for b3 in grid:
            B2, B3 = F(b2), F(b3)
            if B3 > B2:
                continue
            T1, nf = thr(lambda T: nuff1_row(delta_key, [D(T), D(B2), D(B3)])[0], B2)
            if T1 is not None:
                rows.append({"delta": label, "t2_max": b2, "t3_max": b3,
                             "t1_excluded_up_to": s(T1), "next_grid_fails": nf})
    return rows


def table_nurp():
    rows = []
    g2 = ["4", "4.5", "5", "5.5", "6", "6.5", "7", "7.25", "7.5", "7.75", "8", "8.1", "8.2", "8.28",
          "8.5", "8.75", "9", "9.5", "10", "10.5"]
    g3 = ["1", "2", "3", "4", "4.5", "5", "5.5", "6", "6.5", "7", "7.25", "7.5", "7.75", "8", "8.1", "8.2", "8.28"]
    for b2 in g2:
        for b3 in g3:
            B2, B3 = F(b2), F(b3)
            if B3 > B2:
                continue
            T1, nf = thr(lambda T: nurp_row([D(T), D(B2), D(B3), D(B3)])[0], B2)
            if T1 is not None:
                ok, wmin, _ = nurp_row([D(T1), D(B2), D(B3), D(B3)])
                rows.append({"t2_max": b2, "t3_max": b3, "t4_max": b3, "t1_excluded_up_to": s(T1),
                             "next_grid_fails": nf, "min_window_width": str(wmin)})
    return rows


def main():
    out = {}
    out["FC1"] = table_fc1()
    out["T16"] = table_t16()
    out["T15NU"] = table_t15nu()
    out["NUFF1"] = []
    for lab in ["1.00", "1.28", "1.50", "2.00", "2.50", "3.00"]:
        out["NUFF1"] += table_nuff1(D(lab), lab)
    out["NUFF1_RB"] = table_nuff1(DELTA, "1/64 rad")
    out["NURP"] = table_nurp()
    # negative controls: template limits must fail
    assert not nurp_row([D("8.29")] * 4)[0]
    assert nurp_row([D("8.28")] * 4)[0]
    assert not nuff1_row(DELTA, [D("8.04")] * 3)[0]
    assert all(r["next_grid_fails"] for k in out for r in out[k] if "next_grid_fails" in r
               and r.get("t1_excluded_up_to") not in (None, "45"))
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "c13_tables.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print("FC1  (t2=t3<=x -> t1 >):", [(r["t2_max"], r["t1_excluded_up_to"]) for r in out["FC1"]])
    print("T16  :", [(r["tau"], r["T16"]) for r in out["T16"]])
    print("T15NU rows:", len(out["T15NU"]), " sample:",
          [(r["tau(t3<=)"], r["t2_max"], r["t1_excluded_up_to"]) for r in out["T15NU"] if r["tau(t3<=)"] == "2.00"])
    print("NUFF1 rows:", len(out["NUFF1"]), " sample tau=1.50 diag:",
          [(r["t2_max"], r["t1_excluded_up_to"]) for r in out["NUFF1"] if r["delta"] == "1.50" and r["t2_max"] == r["t3_max"]])
    print("NUFF1_RB diag:", [(r["t2_max"], r["t1_excluded_up_to"]) for r in out["NUFF1_RB"] if r["t2_max"] == r["t3_max"]])
    print("NURP rows:", len(out["NURP"]), " diag:",
          [(r["t2_max"], r["t1_excluded_up_to"]) for r in out["NURP"] if r["t2_max"] == r["t3_max"]])
    print("C13_TABLES PASS")


if __name__ == "__main__":
    main()
