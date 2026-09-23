"""rank_cut_check.py -- independent exact checker (worker c14-rev5-lemmas, Team A run 20260924-01)
for master's pair rank cut (MASTER_LEMMAS.tex at f2ed548, section "A rank restriction obtained
from H16-R3").  Written from scratch; imports nothing from master's check_master_math.py or any
producer.  Standard library only, exact Fractions / integers.  Every check raises explicitly
(RuntimeError) on failure, so the script is valid under python -O as well.

What is checked (the analytic argument is in REPORT.txt, section 1):
  C1  near-axis width bound: t <= 1/64  =>  w = cos t + sin t <= 1 + t <= 65/64 < W0 = 5479/5000.
  C2  the exact rational identity
        (1+2b-b^2)(1+a^2) - (1+2a-a^2)(1+b^2) = 2 (b-a) (1 - a - b - a b)
      (polynomial arithmetic on coefficient dictionaries), hence w(b) - w(a) has the sign of b - a
      whenever 1 - a - b - a b > 0; in particular w is increasing on [0, r] because 1 - 2r - r^2 > 0.
  C3  closed form of the true threshold m0 = (5000 - sqrt(19980559)) / 10479  (w(m0) = W0,
      m0 in [0, sqrt2 - 1]), and the exact bracket  r < m0 <= r + 2^-32  by integer squaring;
      also w(r) < W0 < w(r + 2^-32) directly.
  C4  domain constants: MMIN = 1/128 <= tan(1/128) (tan x >= x), MMAX = 41422/100000 > sqrt2 - 1,
      MMIN < r < MMAX.
  C5  cover identity [MMIN,MMAX]^2 = [MMIN,r]^2 u [r,MMAX]x[MMIN,MMAX] u [MMIN,MMAX]x[r,MMAX],
      checked by an exact elementary-cell decomposition (breakpoints MMIN, r, MMAX) and the
      closedness argument; the same for the triple version (at least two coordinates <= r).
  C6  witnesses: the old cross-pair witness (0101,0202) at m = (1/64, 1/64) lies in the cut box;
      classification of every float-feasible point of the shard input disc_cross_20_input.jsonl
      (read from the c14-orbit20 directory, information only); the high-angle diagonal witnesses of
      orbit 20 (witness_in/w20_*.json) lie outside the cut box.
  C7  negative control E1 (archive/legacy_workspace/candidate_data.json, decimals read as exact
      rationals): E1 has more than three tilts > 1/64 (so it is outside the exactly-three class) and
      at least two widths > W0 (so it satisfies H16-R3's conclusion); nothing here excludes it.

Usage (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-01/c14-rev5-lemmas/rank_cut_check.py
Expected last line: RANK CUT CHECK PASS
"""
import glob
import json
import os
import sys
from fractions import Fraction as F
from math import isqrt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))

W0 = F(5479, 5000)
R = F(54310919, 2 ** 30)
MMIN, MMAX = F(1, 128), F(41422, 100000)
EPS = F(1, 64)


def need(cond, msg):
    if not cond:
        raise RuntimeError("CHECK FAILED: " + msg)


def width(m):
    """cos t + sin t with m = tan(t/2):  ((1-m^2) + 2m) / (1+m^2)."""
    return (1 - m * m + 2 * m) / (1 + m * m)


# ---------------------------------------------------------------- tiny exact polynomials in (a, b)
def padd(p, q, sg=1):
    out = dict(p)
    for k, v in q.items():
        out[k] = out.get(k, 0) + sg * v
    return {k: v for k, v in out.items() if v != 0}


def pmul(p, q):
    out = {}
    for (i1, j1), v1 in p.items():
        for (i2, j2), v2 in q.items():
            k = (i1 + i2, j1 + j2)
            out[k] = out.get(k, 0) + v1 * v2
    return {k: v for k, v in out.items() if v != 0}


def C(c):
    return {(0, 0): F(c)}


A_ = {(1, 0): F(1)}
B_ = {(0, 1): F(1)}


def c1_near_axis():
    # cos t <= 1 and sin t <= t for t >= 0, hence cos t + sin t <= 1 + t <= 1 + 1/64 for t <= 1/64
    need(1 + EPS < W0, "65/64 < 5479/5000")
    return {"near_axis_width_upper": str(1 + EPS), "margin": str(W0 - 1 - EPS)}


def c2_identity():
    num_b = padd(padd(C(1), pmul(C(2), B_)), pmul(B_, B_), -1)          # 1 + 2b - b^2
    num_a = padd(padd(C(1), pmul(C(2), A_)), pmul(A_, A_), -1)          # 1 + 2a - a^2
    den_a = padd(C(1), pmul(A_, A_))                                    # 1 + a^2
    den_b = padd(C(1), pmul(B_, B_))
    lhs = padd(pmul(num_b, den_a), pmul(num_a, den_b), -1)
    fac = padd(padd(padd(C(1), A_, -1), B_, -1), pmul(A_, B_), -1)      # 1 - a - b - ab
    rhs = pmul(pmul(C(2), padd(B_, A_, -1)), fac)
    need(padd(lhs, rhs, -1) == {}, "monotonicity identity")
    need(1 - 2 * R - R * R > 0, "1 - 2r - r^2 > 0 (so w increasing on [0, r])")
    # consequence spot checks (not needed for the proof)
    for m in (F(0), MMIN, EPS, R / 2, R):
        need(width(m) <= width(R), "w(m) <= w(r) on [0,r]")
    return {"identity": "(1+2b-b^2)(1+a^2)-(1+2a-a^2)(1+b^2) = 2(b-a)(1-a-b-ab)",
            "one_minus_2r_minus_r2": str(1 - 2 * R - R * R)}


def c3_threshold():
    # w(m) = W0  <=>  (1+W0) m^2 - 2 m + (W0-1) = 0 ; smaller root m0 = (1 - sqrt(2-W0^2))/(1+W0)
    need(2 - W0 * W0 == F(19980559, 25000000), "2 - W0^2")
    Nn = 19980559                      # m0 = (5000 - sqrt(Nn)) / 10479
    need((1 + W0) * 5000 == 10479, "1 + W0 = 10479/5000")
    # m0 is the root lying in [0, sqrt2-1]: the other root (5000+sqrt(Nn))/10479 > 1/2 > sqrt2-1
    need(F(5000 + isqrt(Nn), 10479) > F(1, 2), "second root out of range")
    # r < m0  <=>  sqrt(Nn) < 5000 - 10479 r  (right side positive)
    t = 5000 - 10479 * R
    need(t > 0 and t * t > Nn, "r < m0")
    # m0 <= r + 2^-32  <=>  sqrt(Nn) >= 5000 - 10479 (r + 2^-32)
    t2 = 5000 - 10479 * (R + F(1, 2 ** 32))
    need(t2 > 0 and t2 * t2 <= Nn, "m0 <= r + 2^-32")
    need(width(R) < W0, "w(r) < W0")
    need(width(R + F(1, 2 ** 32)) > W0, "w(r + 2^-32) > W0 (bracket is tight)")
    need(R * 2 ** 32 == int(R * 2 ** 32), "r is a multiple of 2^-32")
    return {"m0_closed_form": "(5000 - sqrt(19980559))/10479", "r": str(R),
            "W0_minus_w_r": str(W0 - width(R)), "bracket": "r < m0 <= r + 2^-32"}


def c4_domain():
    # tan x >= x on [0, pi/2): so m = tan(t/2) > tan(1/128) >= 1/128 = MMIN when t > 1/64
    need(MMAX * MMAX + 2 * MMAX - 1 > 0, "MMAX > sqrt2 - 1")
    need(MMIN < R < MMAX, "MMIN < r < MMAX")
    return {"MMIN": str(MMIN), "MMAX": str(MMAX)}


def in_cut(pt, r=R):
    """closed cut region: at least two coordinates <= r (pair: both)."""
    return sum(1 for m in pt if m <= r) >= 2


def c5_cover():
    # elementary open cells of [MMIN,MMAX]^N for breakpoints MMIN < r < MMAX; the union of the
    # closed pieces is closed, so covering every open cell's midpoint covers the closed domain
    # (each closed piece has all its endpoints among the breakpoints, so an open cell is either
    # inside a piece or disjoint from it).
    import itertools
    bps = [MMIN, R, MMAX]
    cells = [((a + b) / 2) for a, b in zip(bps, bps[1:])]
    res = {}
    for N in (2, 3):
        pieces = []                      # the conservative kept cover: N-1 coordinates >= r
        for S in itertools.combinations(range(N), N - 1):
            pieces.append([(R, MMAX) if i in S else (MMIN, MMAX) for i in range(N)])
        cut_pieces = []                  # the closed cut: two chosen coordinates <= r
        for S in itertools.combinations(range(N), 2):
            cut_pieces.append([(MMIN, R) if i in S else (MMIN, MMAX) for i in range(N)])
        ncell = 0
        for mid in itertools.product(cells, repeat=N):
            ncell += 1
            inkept = any(all(p[i][0] <= mid[i] <= p[i][1] for i in range(N)) for p in pieces)
            incut = any(all(p[i][0] <= mid[i] <= p[i][1] for i in range(N)) for p in cut_pieces)
            need(inkept or incut, "cover identity cell %r" % (mid,))
            # the cut and the kept pieces overlap only on boundaries: no open cell is in both
            need(not (inkept and incut), "open cell in both cut and kept cover")
            need(incut == in_cut(mid), "cut pieces = closed cut region on cells")
        res["N=%d" % N] = {"open_cells": ncell, "kept_pieces": len(pieces), "cut_pieces": len(cut_pieces)}
    return res


def c6_witnesses():
    out = {}
    need(in_cut((EPS, EPS)), "old witness (1/64,1/64) in the cut box")
    need(width(EPS) < W0, "w(1/64) < W0")
    out["old_cross_witness_(0101,0202)_m=(1/64,1/64)"] = {"in_cut": True, "width": str(width(EPS)),
                                                          "width_float": float(width(EPS))}
    base = os.path.join(ROOT, "teams/team-a/runs/20260923-03/c14-orbit20/witness_in")
    path = os.path.join(base, "disc_cross_20_input.jsonl")
    tot = cut = 0
    both_small_pairs = []
    if os.path.exists(path):
        for line in open(path):
            rec = json.loads(line)
            for p in rec["feasible_points"]:
                pt = tuple(F(x) for x in p)
                tot += 1
                if in_cut(pt):
                    cut += 1
                    both_small_pairs.append(["".join(str(v) for v in c) for c in rec["pair"]] + [rec["signs"], [str(x) for x in pt]])
        out["disc_cross_20_input"] = {"points": tot, "in_cut": cut, "examples": both_small_pairs[:6]}
    hi = []
    for f in sorted(glob.glob(os.path.join(base, "w20_*.json"))):
        w = json.load(open(f))
        pt = tuple(F(x) for x in w["m"])
        need(not in_cut(pt), "high-angle witness unexpectedly in the cut: " + f)
        hi.append([os.path.basename(f), [str(x) for x in pt]])
    out["orbit20_witnesses_outside_cut"] = len(hi)
    # orbit20-2's exact point of the strengthened relaxation for (0101,0202) at m = (1/128, 1/128)
    p2 = os.path.join(ROOT, "teams/team-a/runs/20260923-04/c14-orbit20-2/out/exact_0101-0202_pp_m1-128.json")
    if os.path.exists(p2):
        w = json.load(open(p2))
        ms = w.get("m") or w.get("tilts")
        pt = tuple(F(x) for x in ms)
        need(in_cut(pt), "orbit20-2 exact (0101,0202) point in the cut")
        out["orbit20-2_exact_0101-0202_point"] = {"m": [str(x) for x in pt], "in_cut": True}
    return out


def c7_e1():
    path = os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")
    d = json.load(open(path))
    L = F(d["L"])
    need(L < F(11689, 2500), "E1 side below V")
    big_tilt = wide = 0
    sin_lo = EPS - EPS ** 3 / 6          # sin(1/64) >= this; sin(1/64) <= 1/64
    for sq in d["squares"]:
        c, s = abs(F(sq["cos"])), abs(F(sq["sin"]))
        lo = min(c, s)                    # = sin(unsigned tilt) up to the 60-digit rounding
        if lo > EPS + F(1, 10 ** 20):
            big_tilt += 1
        else:
            need(lo < sin_lo - F(1, 10 ** 20), "E1 tilt too close to 1/64 to classify")
        if c + s > W0 + F(1, 10 ** 20):
            wide += 1
        else:
            need(c + s < W0 - F(1, 10 ** 20), "E1 width too close to W0 to classify")
    need(big_tilt > 3, "E1 outside the exactly-three class")
    need(wide >= 2, "E1 satisfies H16-R3's conclusion")
    return {"E1_tilts_gt_1/64": big_tilt, "E1_widths_gt_W0": wide, "L": float(L)}


def main():
    res = {"C1": c1_near_axis(), "C2": c2_identity(), "C3": c3_threshold(), "C4": c4_domain(),
           "C5": c5_cover(), "C6": c6_witnesses(), "C7": c7_e1()}
    with open(os.path.join(HERE, "rank_cut_check.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    c6 = res["C6"]
    print("C1 near-axis width <= 65/64 < W0; C2 identity + 1-2r-r^2 > 0; C3 r < m0 <= r+2^-32;",
          "C4 domain ok; C5 cover N=2,3 ok;")
    print("C6 old witness in cut; disc_cross points in cut:", c6.get("disc_cross_20_input", {}).get("in_cut"),
          "of", c6.get("disc_cross_20_input", {}).get("points"), "; orbit-20 high-angle witnesses outside cut:",
          c6["orbit20_witnesses_outside_cut"])
    print("C7 E1: tilts > 1/64:", res["C7"]["E1_tilts_gt_1/64"], "widths > W0:", res["C7"]["E1_widths_gt_W0"])
    print("RANK CUT CHECK PASS")


if __name__ == "__main__":
    main()
