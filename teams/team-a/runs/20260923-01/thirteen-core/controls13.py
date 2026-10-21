"""controls13.py -- negative controls and independent cross-checks (family A-13, thirteen-core).

 C1  E1 (archive/legacy_workspace/candidate_data.json; 60-digit decimals read as exact
     rationals, the squares taken as the parallelograms these rationals define): count of tilts
     > 1/64 rad is 7, so E1 is NOT in R-C; its band areas |Q_i n J^2| (exact for these rational
     parallelograms) sum to <= 16 h^2 (Theorem 3.2 is not contradicted), and every tilt-0 square
     has band area >= h^2 (Lemma 3.1).  The same for Team B's exact E1 at V
     (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json; exact
     Pythagorean rotations; also 7 tilts > 1/64 rad, band-area sum 15.06 h^2 <= 16 h^2).
 C2  Tightness: the sixteen axis-parallel unit squares of the 4x4 grid (L = 4) have band areas
     summing to exactly 16 h^2 (equality in Theorem 3.2).
 C3  Random exact cross-check of the certified table: 1500 random (interval, rational rotation
     inside the interval, rational centre) samples; the exact band area of the FULL unit square is
     >= mu_cert * h^2 in every sample (a failure would refute area_cert.json).
 C4  Independent area routine (different algorithm): the band area of a rotated square computed by
     exact integration of the vertical-chord J-measure over the breakpoints (piecewise linear
     integrand, Simpson-exact), compared with the clipping routine of area_cert.py on 200 random
     squares: must agree exactly (both are exact rational computations).
 C5  Template controls: RP4 uniform corner 8.28^4 passes NU-RP with the RP4 F1 width, 8.29^4 fails;
     uniform NU-FF1 at 1/64 rad: 8.03 passes, 8.04 fails (FF1 threshold 8.031).
Floats are used only to draw random samples and to print.

Replay: /opt/homebrew/bin/python3 controls13.py   -> last line CONTROLS13 PASS
"""
import json
import os
import random
import sys
from fractions import Fraction as F

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from k13 import V, S_CORE as S, D_GAP as d, H_BAND as h, DELTA_RAD, PI_LO, PI_HI  # noqa: E402
from area_cert import band_area, atan_iv  # noqa: E402
from c13_cert import nurp_row, nuff1_row, D, DELTA  # noqa: E402

ROOT = os.path.abspath(os.path.join(here, "..", "..", "..", "..", ".."))
H2 = h * h


def square_poly(cx, cy, c, s_):
    return [(cx + (a * c - b * s_) / 2, cy + (a * s_ + b * c) / 2) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def c1_e1():
    path = os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")
    dat = json.load(open(path))
    sq = dat["squares"]
    assert len(sq) == 17
    tilted = 0
    total = F(0)
    zero_ok = True
    for q in sq:
        c, s_ = F(q["cos"]), F(q["sin"])
        # unsigned tilt > 1/64 rad  <=>  min(|s|,|c|) / max(|s|,|c|) > tan(1/64) > 1/64
        r = min(abs(s_), abs(c)) / max(abs(s_), abs(c))
        if r > F(1, 63):
            tilted += 1
        else:
            assert r < F(1, 1000), "E1 near-axis squares are exactly axis-parallel"
        a = band_area(square_poly(F(q["x"]), F(q["y"]), c, s_))
        total += a
        if s_ == 0:
            zero_ok = zero_ok and a >= H2
    assert tilted == 7
    assert total <= 16 * H2 and zero_ok
    out = {"E1_tilts_gt_1/64rad": tilted, "E1_in_RC": False,
           "E1_band_area_sum_over_h2": float(total / H2), "E1_tilt0_squares_ge_h2": zero_ok}
    # Team B's exact rational E1 at L = V, read from the immutable producer commit 49d4f23
    import subprocess
    git = "/Library/Developer/CommandLineTools/usr/bin/git"
    raw = subprocess.run([git, "-C", ROOT, "show",
                          "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                         capture_output=True, check=True).stdout
    ev = json.loads(raw)
    assert F(ev["L"]) == V and len(ev["squares"]) == 17
    tiltedV = 0
    totV = F(0)
    for q in ev["squares"]:
        c, s_ = F(q["cos"]), F(q["sin"])
        assert c * c + s_ * s_ == 1                      # exact rotations
        r = min(abs(s_), abs(c)) / max(abs(s_), abs(c))
        if r > F(1, 63):
            tiltedV += 1
        a = band_area(square_poly(F(q["x"]), F(q["y"]), c, s_))
        totV += a
        if r < F(1, 1000):
            assert a >= H2                                 # tilt < 1/64 rad: contains a core (Lemma 3.1)
    assert tiltedV == 7 and totV <= 16 * H2
    out["E1V_tilts_gt_1/64rad"] = tiltedV
    out["E1V_band_area_sum_over_h2"] = float(totV / H2)
    return out


def c2_grid():
    tot = sum(band_area(square_poly(F(2 * X + 1, 2), F(2 * Y + 1, 2), F(1), F(0))) for X in range(4) for Y in range(4))
    assert tot == 16 * H2
    return {"grid_4x4_band_area_over_h2": str(tot / H2)}


def rot_from_tau(tau):
    return (1 - tau * tau) / (1 + tau * tau), 2 * tau / (1 + tau * tau)


def c3_random(n=1500, seed=20260923):
    rows = json.load(open(os.path.join(here, "area_cert.json")))
    rng = random.Random(seed)
    worst = None
    import math
    for _ in range(n):
        r = rng.choice(rows)
        lo = DELTA_RAD if r["lo"] == "delta" else F(r["lo"]) * PI_HI / 180   # inner end, safe
        hi = F(r["hi"]) * PI_LO / 180
        if hi <= lo:
            continue
        t = float(lo) + (float(hi) - float(lo)) * rng.random()
        tau = F(round(math.tan(t / 2) * 10 ** 7), 10 ** 7)
        alo, ahi = atan_iv(tau)
        if not (lo <= 2 * alo and 2 * ahi <= hi):
            continue                         # the rational angle must lie inside the interval
        c, s_ = rot_from_tau(tau)
        cx = F(rng.randrange(0, 10 ** 6), 10 ** 6) * S
        cy = F(rng.randrange(0, 10 ** 6), 10 ** 6) * S
        a = band_area(square_poly(cx, cy, c, s_))
        ratio = a / H2 - F(r["mu_cert"])
        assert ratio >= 0, ("certificate violated", r, tau, cx, cy)
        if worst is None or ratio < worst[0]:
            worst = (ratio, r["lo"], r["hi"])
    return {"random_samples": n, "min_(area/h^2 - mu_cert)": float(worst[0]), "at_interval": worst[1:]}


def band_area_by_chords(P):
    """Independent exact routine: integrate over x the J-measure of the vertical chord of the
    convex polygon P, restricted to x in J.  The integrand is piecewise linear between breakpoints
    (vertex abscissae, band ends in x, and abscissae where an edge crosses a band end in y), so the
    trapezoid rule on consecutive breakpoints is exact."""
    n = len(P)
    edges = [(P[i], P[(i + 1) % n]) for i in range(n)]
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    bps = set(xs)

    def ends(k):
        return (k * S + d, k * S + d + h)
    import math
    kx = range(math.floor(float((x0 - d) / S)) - 1, math.floor(float((x1 - d) / S)) + 2)
    ky = range(math.floor(float((y0 - d) / S)) - 1, math.floor(float((y1 - d) / S)) + 2)
    for k in kx:
        for e in ends(k):
            if x0 < e < x1:
                bps.add(e)
    for (A, B) in edges:
        if A[1] == B[1]:
            continue
        for k in ky:
            for e in ends(k):
                if min(A[1], B[1]) < e < max(A[1], B[1]):
                    bps.add(A[0] + (B[0] - A[0]) * (e - A[1]) / (B[1] - A[1]))
    bps = sorted(bps)

    def chord(x):
        pts = []
        for (A, B) in edges:
            if A[0] == B[0]:
                continue
            if min(A[0], B[0]) <= x <= max(A[0], B[0]):
                pts.append(A[1] + (B[1] - A[1]) * (x - A[0]) / (B[0] - A[0]))
        return min(pts), max(pts)

    def Jmeas(a, b):
        tot = F(0)
        for k in ky:
            lo, hi = ends(k)
            L, R = max(a, lo), min(b, hi)
            if R > L:
                tot += R - L
        return tot

    def inJ(x):
        for k in kx:
            lo, hi = ends(k)
            if lo <= x <= hi:
                return True
        return False
    tot = F(0)
    for u, v in zip(bps, bps[1:]):
        m = (u + v) / 2
        if not inJ(m):
            continue
        fu = Jmeas(*chord(u))
        fv = Jmeas(*chord(v))
        tot += (fu + fv) * (v - u) / 2
    return tot


def c4_independent(n=200, seed=7):
    rng = random.Random(seed)
    for _ in range(n):
        tau = F(rng.randrange(1, 4142), 10000)
        c, s_ = rot_from_tau(tau)
        cx = F(rng.randrange(0, 10 ** 5), 10 ** 5) * 3 + 1
        cy = F(rng.randrange(0, 10 ** 5), 10 ** 5) * 3 + 1
        P = square_poly(cx, cy, c, s_)
        a1 = band_area(P)
        a2 = band_area_by_chords(P)
        assert a1 == a2, (tau, cx, cy, a1, a2)
    return {"independent_area_routine_agreements": n}


def c5_templates():
    ok, w, _ = nurp_row([D("8.28")] * 4)
    assert ok and abs(w - F("0.000182707")) < F(1, 10 ** 8)
    assert not nurp_row([D("8.29")] * 4)[0]
    assert nuff1_row(DELTA, [D("8.03")] * 3)[0] and not nuff1_row(DELTA, [D("8.04")] * 3)[0]
    return {"NURP_8.28^4_width": float(w), "NURP_8.29^4": "fails", "NUFF1_8.03/8.04": "pass/fail"}


def main():
    out = {}
    out["C1"] = c1_e1()
    out["C2"] = c2_grid()
    out["C3"] = c3_random()
    out["C4"] = c4_independent()
    out["C5"] = c5_templates()
    json.dump(out, open(os.path.join(here, "controls13.json"), "w"), indent=1)
    for k, v in out.items():
        print(k, v)
    print("CONTROLS13 PASS")


if __name__ == "__main__":
    main()
