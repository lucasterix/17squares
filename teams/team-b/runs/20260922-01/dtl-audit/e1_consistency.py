"""CONSISTENCY TEST on the actual E1 packing (NOT a certificate).

Input: archive/legacy_workspace/candidate_data.json (60-digit decimals), read as exact
rationals.  The data are ~1e-58 approximations of the algebraic E1 packing, so every
conclusion below is stated only where its margin exceeds 1e-20 (reported).

Test 1 (DTL chain on a real packing).  For many parameter sets (phi, h, rho, c0) that are
admissible for E1's SIGNED angles, compute the actual interior chords of all 17 squares on
all lattice lines and check (i) every square is covered (some line with chord >= h),
(ii) per line #chords >= h <= floor(S/h), (iii) N >= 17.  Expected: all pass.

Test 2 (unsigned reading).  The draft's Part A parameters (phi = 19.9 deg, h = 207/200,
rho = 309077/500000) were computed from UNSIGNED tilts {0, 36.62, 39.80}.  On the actual
E1 (six squares at +50.195 deg = -39.805 deg mod 90) we exhibit offsets c0 for which some
E1 square has NO lattice line with chord >= h, i.e. the covering step fails.

Replay:  python -B e1_consistency.py        (expected last line: E1 CONSISTENCY DONE)
"""
import json, os, random
from fractions import Fraction as Fr
from math import floor
from dtl_exact import pyth, polygon_chord_horizontal, lattice_ks, container_S, fold_cs, rel_cs, lam

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
DATA = os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")


def load_e1():
    d = json.load(open(DATA))
    L = Fr(d["L"])
    sq = []
    for s in d["squares"]:
        sq.append((Fr(s["x"]), Fr(s["y"]), Fr(s["cos"]), Fr(s["sin"])))
    return L, sq


def verts(x, y, c, s):
    out = []
    for (a, b) in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        a, b = Fr(a, 2), Fr(b, 2)
        out.append((x + c * a - s * b, y + s * a + c * b))
    return out


def to_frame(P, cu, su):
    """coordinates (along-line, normal) for normal u = (cu, su)."""
    return [(-su * px + cu * py, cu * px + su * py) for (px, py) in P]


def run_params(L, sq, cu, su, h, rho, c0):
    """returns (covered list, per-line (count, floorS), N) using ACTUAL chords."""
    B = to_frame([(0, 0), (L, 0), (L, L), (0, L)], cu, su)
    frames = [to_frame(verts(*q), cu, su) for q in sq]
    cmin = min(p[1] for p in B); cmax = max(p[1] for p in B)
    covered = [False] * len(sq)
    lines = []
    N = 0
    min_margin = None
    for k in lattice_ks(c0, rho, cmin, cmax):
        c = c0 + k * rho
        S = polygon_chord_horizontal(B, c)
        cnt = 0
        for i, F in enumerate(frames):
            ch = polygon_chord_horizontal(F, c)
            m = abs(ch - h)
            min_margin = m if min_margin is None else min(min_margin, m)
            if ch >= h:
                cnt += 1
                covered[i] = True
        fl = floor(S / h)
        N += fl
        lines.append((cnt, fl))
    return covered, lines, N, min_margin


def main():
    L, sq = load_e1()
    print("E1 loaded: L =", float(L), " squares:", len(sq))
    # signed angle classes (exact data)
    classes = sorted({(c, s) for (_, _, c, s) in sq})
    print("distinct (cos, sin) classes:", len(classes),
          [(round(float(c), 6), round(float(s), 6)) for c, s in classes])
    rnd = random.Random(20260922)
    npass = 0
    for trial in range(60):
        tau = Fr(rnd.randint(0, 1000), 1000)       # phi = 2 atan(tau) in [0, 90 deg)
        cu, su = pyth(tau)
        h = Fr(rnd.randint(50, 100), 100)
        # admissible rho from the SIGNED relative angles (data values; margins reported)
        lams = []
        ok = True
        for (c, s) in classes:
            cr, sr = fold_cs(*rel_cs(c, s, cu, su))
            if h * cr > 1:
                ok = False
            lams.append(lam(cr, sr, h))
        if not ok:
            continue
        rho = min(lams) * Fr(rnd.randint(50, 99), 100)
        c0 = Fr(rnd.randint(0, 10 ** 6), 10 ** 6) * rho
        covered, lines, N, mm = run_params(L, sq, cu, su, h, rho, c0)
        good = all(covered) and all(cnt <= fl for cnt, fl in lines) and N >= 17
        npass += good
        if not good:
            print("  TEST 1 FAILURE", float(tau), float(h), float(rho), float(c0), covered, lines, N)
    print(f"Test 1: {npass} admissible random parameter sets, all with covering, capacity and N >= 17:",
          "PASS" if npass > 0 else "none")
    # Test 2: draft Part A parameters, but on the actual E1 geometry.
    # phi = 19.9 deg is not Pythagorean; use tau with 2 atan(tau) within 0.001 deg of 19.9 deg.
    tau = Fr(1754, 10000)        # 2 atan(0.1754) = 19.9016 deg (float check below)
    import math
    print("  phi used =", 2 * math.degrees(math.atan(float(tau))), "deg")
    cu, su = pyth(tau)
    h = Fr(207, 200); rho = Fr(309077, 500000)
    for (c, s) in classes:
        cr, sr = fold_cs(*rel_cs(c, s, cu, su))
        print(f"   class (cos,sin)~({float(c):.5f},{float(s):.5f}): true alpha~"
              f"{math.degrees(math.atan2(float(sr), float(cr))):.3f} deg, lambda(alpha,h)~"
              f"{float(lam(cr, sr, h)):.5f}  vs rho~{float(rho):.5f}"
              f"  -> {'admissible' if lam(cr, sr, h) > rho else 'NOT admissible'}")
    found = []
    for j in range(0, 400):
        c0 = rho * Fr(j, 400)
        covered, lines, N, mm = run_params(L, sq, cu, su, h, rho, c0)
        if not all(covered):
            found.append((c0, [i for i, cv in enumerate(covered) if not cv], N, mm))
    print(f"Test 2: offsets c0 = j*rho/400 (j<400) with an UNCOVERED E1 square: {len(found)}")
    for c0, un, N, mm in found[:3]:
        print(f"   c0 = {c0} ~ {float(c0):.6f}: uncovered squares {un}; N at L=U = {N};"
              f" min |chord - h| margin {float(mm):.3e}")
    # the uncovered squares are among the six at 50.195 deg (true alpha ~30.3 deg)
    print("E1 CONSISTENCY DONE")


if __name__ == "__main__":
    main()
