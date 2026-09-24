"""ca_cross.py -- non-author exact audit checks of the master candidate ATC-CROSS (b90787a,
research/master/watchdog-review-20260924-05/CROSS_COMPARISON.md) and of the SAC17 controls it depends on.

Own code (ca_geom, ca_kernel), Python standard library, fractions.Fraction for every decision.  The master
checker check_cross_model.py was READ but is not imported or run; its output JSON (copied to
inputs/CROSS_MODEL_CHECKS.master.json) is only compared against, as data.  Never run with python -O.

Replay (from this directory):  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 ca_cross.py
Expected last line:            CA-CROSS EXACT CHECKS PASS <N>
"""
import hashlib
import json
import os
import random
import sys
from fractions import Fraction as Fr

from ca_geom import (Rect, unit_square, sat, gap, wall_margin, frame_m, J, dot, neg, sgn, HALF,
                     interior_chord_vertical, interior_chord_horizontal, intersection_polygon)
from ca_kernel import common_sine, EPS, CSTAR

HERE = os.path.dirname(os.path.abspath(__file__))
V = Fr(11689, 2500)
S_CORE = Fr(3937, 4000)
RHO = Fr(1, 10 ** 8)
ETA = Fr(1, 10 ** 6)
N = [0]
OUT = {}


def check(cond, msg):
    N[0] += 1
    if not cond:
        print("FAIL:", msg)
        sys.exit(1)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def load():
    p = os.path.join(HERE, "inputs", "SAC17_POSES.json")
    check(sha(p) == "d8223b645c64e4d0a77203fb4222e47485cdb0da20d73bf14286acf7e333834f", "SAC17 sha256 pin")
    d = json.load(open(p))
    check(Fr(d["L"]) == V and Fr(d["epsilon"]) == EPS and Fr(d["uniform_coordinate_and_frame_radius"]) == RHO,
          "SAC17 header L, eps, rho")
    sq = []
    for r in d["squares"]:
        c, s = Fr(r["cos"]), Fr(r["sin"])
        check(c * c + s * s == 1, "genuine unit reference frame")
        sq.append(unit_square((Fr(r["x"]), Fr(r["y"])), (c, s)))
    near = [i for i in range(17) if sq[i].u == (1, 0)]
    check(near == d["near_indices"] and len(near) == 10, "ten near-axis squares at angle 0")
    tilted = [i for i in range(17) if i not in near]
    check(tilted == d["tilted_indices"], "seven tilted squares")
    return d, sq, near, tilted


def l1(n):
    return abs(n[0]) + abs(n[1])


def disp(i, near):
    """per-coordinate vertex displacement bound over the rho-domain (proof in REPORT.txt, section A.4)."""
    return RHO if i in near else 2 * RHO


def bars(sq, i, side=S_CORE):
    q = sq[i]
    return {"V": Rect(q.p, (1, 0), side / 2, HALF), "H": Rect(q.p, (1, 0), HALF, side / 2)}


# ------------------------------------------------------------------------------------------------------
def part_A(d, sq, near, tilted):
    print("A  ATC-CROSS: 320 bar-versus-full-square certificates, uniform over the rho-domain")
    master = json.load(open(os.path.join(HERE, "inputs", "CROSS_MODEL_CHECKS.master.json")))
    mrows = {(r["near_square"], r["bar"], r["other_square"]): Fr(r["gap"]) for r in master["separations"]}
    check(len(mrows) == 320, "master JSON has 320 distinct rows")
    rows = []
    for i in near:
        for lab, B in bars(sq, i).items():
            for j in range(17):
                if j == i:
                    continue
                g, n = sat(B, sq[j])
                check(n[0] * n[0] + n[1] * n[1] == 1, "certificate normal is a unit vector")
                check(l1(n) ** 2 <= Fr(9, 4), "|n_x|+|n_y| <= 3/2 (exact, via square)")
                loss = l1(n) * (disp(i, near) + disp(j, near))   # bar vertices move like its centre
                check(g - loss > 0, "uniform bar gap positive (%d %s %d)" % (i, lab, j))
                check(g - 6 * RHO > 0, "master's conservative 6 rho bound also positive")
                key = (i, "vertical" if lab == "V" else "horizontal", j)
                check(mrows[key] == g, "own SAT gap equals master gap for %s" % (key,))
                rows.append((g, loss, i, lab, j, n))
    check(len(rows) == 320, "320 certificates")
    gmin = min(r[0] for r in rows)
    umin = min(r[0] - r[1] for r in rows)
    check(gmin == Fr(299, 20000000), "minimum bar gap 299/20000000")
    check(gmin - 6 * RHO == Fr(1489, 100000000), "master uniform residual 1489/100000000")
    arg = min(rows, key=lambda r: r[0])
    print("   320 exact certificates; min gap %s (%.4e) at bar %s of %d vs %d; own uniform min %.4e"
          % (gmin, float(gmin), arg[3], arg[2], arg[4], float(umin)))
    # table for i = 15 (the master's four displayed margins)
    tab = {("V", 3): Fr(3031772398957607, 501219115393000000), ("V", 7): Fr(148173429068723, 23447990583250000),
           ("H", 3): Fr(1263169285848241, 250609557696500000), ("H", 7): Fr(440531012646467, 93791962333000000)}
    C, S = sq[3].u
    P, Q = sq[7].u
    n3, n7 = (S, -C), (P, Q)
    a = sq[15].p
    b15 = bars(sq, 15)
    for (lab, j), val in tab.items():
        g, n = sat(b15[lab], sq[j])
        check(g == val, "master table value for %s_15 vs %d" % (lab, j))
    # closed forms along the fixed normals n3, n7 (the directed normals from 15 to the obstacle)
    check(dot(n3, (sq[3].p[0] - a[0], sq[3].p[1] - a[1])) == (1 + C + S) / 2 - ETA, "defining equation, obstacle 3")
    check(dot(n7, (sq[7].p[0] - a[0], sq[7].p[1] - a[1])) == (1 + P + Q) / 2 - ETA, "defining equation, obstacle 7")
    cf = {("V", 3): S * (1 - S_CORE) / 2 - ETA, ("H", 3): C * (1 - S_CORE) / 2 - ETA,
          ("V", 7): P * (1 - S_CORE) / 2 - ETA, ("H", 7): Q * (1 - S_CORE) / 2 - ETA}
    for (lab, j), val in cf.items():
        n = n3 if j == 3 else n7
        check(gap(n, b15[lab], sq[j]) == val, "closed-form fixed-normal margin %s_15 vs %d" % (lab, j))
        check(gap(n, sq[15], sq[j]) == -ETA, "full-square margin along the same normal is -eta")
        check(tab[(lab, j)] == val, "master table value is attained on the closed-form normal")
    OUT["A_bars"] = {"count": 320, "min_gap": str(gmin), "min_gap_pair": [arg[2], arg[3], arg[4]],
                     "own_uniform_min_gap": str(umin), "master_uniform_min": str(gmin - 6 * RHO),
                     "i15_closed_forms": {"%s_15_vs_%d" % k: str(v) for k, v in cf.items()}}
    # full squares at angle 0: exactly two conflicts, each with SAT margin exactly -eta
    conf, minpos, minpos_pair = [], None, None
    for i in range(17):
        for j in range(i + 1, 17):
            g, n = sat(sq[i], sq[j])
            if g < 0:
                conf.append((i, j, g))
            else:
                loss = l1(n) * (disp(i, near) + disp(j, near))
                check(g - loss > 0, "full pair %d,%d uniformly disjoint" % (i, j))
                if minpos is None or g < minpos:
                    minpos, minpos_pair = g, (i, j)
    check([(i, j) for i, j, _ in conf] == [(3, 15), (7, 15)], "exactly (3,15),(7,15) overlap at angle 0")
    check(all(g == -ETA for _, _, g in conf), "both conflicts have SAT margin exactly -eta")
    check(minpos == Fr(187271975535131, 12530477884825000000), "E-A minimum other full-pair margin")
    wm = min(wall_margin(q, V) for q in sq)
    check(wm == Fr(187, 25000000) and wm > 2 * RHO, "reference wall margin 187/25000000 > 2 rho")
    print("   full squares at angle 0: conflicts %s (margin -eta), min other margin %.6e at %s, wall %s"
          % ([(i, j) for i, j, _ in conf], float(minpos), minpos_pair, wm))
    OUT["A_full_pairs"] = {"conflicts": [[i, j, str(g)] for i, j, g in conf], "min_other": str(minpos),
                           "min_other_pair": list(minpos_pair), "wall_margin": str(wm)}
    # ATC numeric facts (the admitted lemma's constants) recomputed
    flat = 1 - EPS - EPS * EPS / 2 - S_CORE
    inside = 1 - S_CORE * (1 + EPS)
    slope = Fr(1, 63) - EPS / (1 - EPS * EPS / 2)
    check(flat == Fr(3, 1024000) and inside == Fr(19, 51200) and slope == Fr(127, 516033), "ATC constants")
    check(Fr(128, 8191) < Fr(1, 63), "slope bound 128/8191 < 1/63")
    # coverage: at angle 0 the chord of Q_i on every strictly core-intersecting line is the full unit
    # interval, which lies in the OPEN bar; exact spot checks on lines near the strip edges
    for i in near:
        q = sq[i]
        for t in (q.p[0] - S_CORE / 2 + RHO * RHO, q.p[0], q.p[0] + S_CORE / 2 - RHO * RHO):
            ch = interior_chord_vertical(q, t)
            check(ch == (q.p[1] - HALF, q.p[1] + HALF), "vertical chord is (y-1/2, y+1/2)")
        for t in (q.p[1] - S_CORE / 2 + RHO * RHO, q.p[1] + S_CORE / 2 - RHO * RHO):
            ch = interior_chord_horizontal(q, t)
            check(ch == (q.p[0] - HALF, q.p[0] + HALF), "horizontal chord is (x-1/2, x+1/2)")
    return rows


# ------------------------------------------------------------------------------------------------------
def part_B(d, sq, near, tilted):
    print("B  scope: omitted corners, all-pair chord disjointness on every near-core line, larger cores")
    a = sq[15].p
    h = (1 - S_CORE) / 4
    corner_c = (1 + S_CORE) / 4
    corners = {}
    for sx, sy, name in ((1, 1, "UR"), (-1, 1, "UL"), (-1, -1, "LL"), (1, -1, "LR")):
        corners[name] = Rect((a[0] + sx * corner_c, a[1] + sy * corner_c), (1, 0), h, h)
    check(corners["UR"].hu * 2 == Fr(63, 8000), "corner squares of side (1-s)/2 = 63/8000")
    live = {}
    for j in (3, 7):
        live[j] = []
        for name, K in corners.items():
            g, n = sat(K, sq[j])
            loss = l1(n) * (RHO + 2 * RHO)
            if g - loss > 0:
                continue
            live[j].append(name)
    check(live[3] == ["LR"] and live[7] == ["UR"], "overlap with 3 only in the LR corner, with 7 only in UR")
    # int(Q15 cap Qj) lies in Q15 minus (V15 u H15) (bars are uniformly disjoint from Qj, part A),
    # hence in the union of the four closed corner squares, hence (uniformly) in the live corner.
    for j in (3, 7):
        poly = intersection_polygon(sq[15], sq[j])
        K = corners[live[j][0]]
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        check(len(poly) >= 3, "reference overlap polygon with %d is non-degenerate" % j)
        check(K.p[0] - K.hu <= min(xs) and max(xs) <= K.p[0] + K.hu and
              K.p[1] - K.hv <= min(ys) and max(ys) <= K.p[1] + K.hv, "reference overlap inside the corner")
        OUT.setdefault("B_overlap_bbox", {})[str(j)] = [float(min(xs)), float(max(xs)), float(min(ys)), float(max(ys))]
    # every near square's open core strips miss the live corners uniformly (centres move <= rho each)
    for j in (3, 7):
        K = corners[live[j][0]]
        kx0, kx1, ky0, ky1 = K.p[0] - K.hu, K.p[0] + K.hu, K.p[1] - K.hv, K.p[1] + K.hv
        for i in near:
            if i == 15:
                # same centre: the corner lies outside 15's own open strips exactly (closed corner vs open strip)
                check(kx0 >= sq[15].p[0] + S_CORE / 2 or kx1 <= sq[15].p[0] - S_CORE / 2, "own vertical strip")
                check(ky0 >= sq[15].p[1] + S_CORE / 2 or ky1 <= sq[15].p[1] - S_CORE / 2, "own horizontal strip")
                continue
            xi, yi = sq[i].p
            okx = kx1 + 2 * RHO < xi - S_CORE / 2 or kx0 - 2 * RHO > xi + S_CORE / 2
            oky = ky1 + 2 * RHO < yi - S_CORE / 2 or ky0 - 2 * RHO > yi + S_CORE / 2
            check(okx and oky, "near square %d core strips miss the live corner of (15,%d) uniformly" % (i, j))
    print("   int(Q15 cap Q3) in the LR corner, int(Q15 cap Q7) in the UR corner (uniformly);"
          " no near core strip meets them")
    # strict strip boundary: even the closed bar is separated, so lines through core edges are also fine
    # (already implied by gap > 0 in part A).  Largest guaranteed axis core for |tau| <= eps:
    # side sigma works for all |tau| <= eps iff sigma (cos eps + sin eps) <= 1.  Show sigma_max < 65/66.
    sin_lo = EPS - EPS ** 3 / 6
    cos_lo = 1 - EPS * EPS / 2
    check(cos_lo + sin_lo > Fr(66, 65), "cos eps + sin eps > 66/65, so every guaranteed axis core has side < 65/66")
    sig = Fr(65, 66)
    worst = None
    for i in near:
        for lab, B in bars(sq, i, sig).items():
            for j in range(17):
                if j == i:
                    continue
                g, n = sat(B, sq[j])
                loss = l1(n) * (disp(i, near) + disp(j, near))
                check(g - loss > 0, "bar of side 65/66 uniformly disjoint (%d %s %d)" % (i, lab, j))
                worst = g - loss if worst is None else min(worst, g - loss)
    # fixed-normal threshold of the four critical margins: sigma < 1 - 2 eta / min(C,S,P,Q)
    C, S = sq[3].u
    P, Q = sq[7].u
    thr = 1 - 2 * ETA / min(C, S, P, Q)
    print("   bars of side 65/66 (> every guaranteed axis core) still pass all 320 tests uniformly (min %.3e);"
          " critical fixed-normal threshold sigma < %.9f" % (float(worst), float(thr)))
    OUT["B_scope"] = {"live_corners": {"3": live[3], "7": live[7]}, "sigma_65_66_uniform_min": str(worst),
                      "fixed_normal_threshold": str(thr)}
    # lines OUTSIDE the ATC strips do see the angle-0 conflict: the LR vertex of Q15 lies in the fixed inner
    # square P3 = Q(p3,u3,1-6rho) of the tilted square 3 (Lemma inner), and a vertical line just left of it
    # carries overlapping chords of Q15 and Q3 (reference pose, exact).
    v = (a[0] + HALF, a[1] - HALF)
    q3 = sq[3]
    depth = min(HALF - abs(dot((v[0] - q3.p[0], v[1] - q3.p[1]), q3.u)),
                HALF - abs(dot((v[0] - q3.p[0], v[1] - q3.p[1]), J(q3.u))))
    check(depth > 3 * RHO, "LR vertex of Q15 is inside the inner square P3 (depth > 3 rho)")
    t0 = v[0] - Fr(1, 10 ** 7)
    c15 = interior_chord_vertical(sq[15], t0)
    c3 = interior_chord_vertical(q3, t0)
    check(c15 is not None and c3 is not None and max(c15[0], c3[0]) < min(c15[1], c3[1]),
          "chords of Q15 and Q3 overlap on the line x = t0")
    for i in near:
        xi = sq[i].p[0]
        check(not (xi - S_CORE / 2 < t0 < xi + S_CORE / 2), "t0 is outside every near vertical core strip")
    print("   LR vertex of Q15 has depth %.3e in Q3 (> 3 rho); on x = t0 (outside all ATC strips) the chords of"
          " Q15 and Q3 overlap by %.3e" % (float(depth), float(min(c15[1], c3[1]) - max(c15[0], c3[0]))))
    OUT["B_outside_line"] = {"t0": str(t0), "depth_in_Q3": str(depth),
                             "overlap_length": str(min(c15[1], c3[1]) - max(c15[0], c3[0]))}


# ------------------------------------------------------------------------------------------------------
def part_C(d, sq, near, tilted):
    print("C  dependency re-derivation: SHARED-ANGLE exclusion of {3,7,15} and SAC17 pairwise feasibility")
    C, S = sq[3].u
    P, Q = sq[7].u
    a = sq[15].p
    ell = 1 - 6 * RHO
    table = {3: (Fr(1, 10), Fr(1, 25), Fr(2, 3), Fr(13, 20), Fr(6, 5), Fr(9, 10 ** 7)),
             7: (Fr(9, 50), Fr(1, 4), Fr(2, 5), Fr(9, 10), Fr(119, 100), Fr(9, 10 ** 7))}
    demand = {}
    for i, n in ((3, (S, -C)), (7, (P, Q))):
        w = abs(n[0]) + abs(n[1])
        b = n[1] * sgn(n[0]) - n[0] * sgn(n[1])
        dd = (sq[i].p[0] - a[0], sq[i].p[1] - a[1])
        K = (1 + ell * (w * CSTAR - abs(b) * EPS)) / 2
        q = (abs(b) * CSTAR - w * EPS,
             K - abs(dd[0]) - EPS * abs(dd[1]) - (1 + EPS) * RHO,
             K - abs(dd[1]) - EPS * abs(dd[0]) - (1 + EPS) * RHO,
             (1 + ell) / 2 - abs(dot(J(n), dd)) - w * RHO,
             dot(n, dd) - w * RHO,
             ETA - (3 + w) * RHO)
        for k in range(6):
            check(q[k] >= table[i][k] > 0, "table bound %d for obstacle %d is a valid lower bound" % (k + 1, i))
        check(dot(n, dd) == (1 + w) / 2 - ETA, "deficit equation for obstacle %d" % i)
        # forced branch => h_A(n) <= <n,d> + w rho - ell/2 = w/2 - eta + (3+w) rho < w/2
        g = dot(n, dd) + w * RHO - ell / 2
        check(g == w / 2 - ETA + (3 + w) * RHO and g < w / 2, "strict support deficit for obstacle %d" % i)
        demand[i] = -sgn(b)
    check(demand == {3: -1, 7: 1}, "obstacle 3 demands alpha < 0, obstacle 7 demands alpha > 0")
    # own kernel at the reference pose (fixed centres, fixed frames): control, not the uniform proof
    h = common_sine(a, [sq[3], sq[7]])
    check(h[0][0] != [] and h[-1][0] == [], "own kernel: 15 vs {3,7} nonempty at pass 1, empty later")
    OUT["C_kernel_passes_15_vs_3_7"] = len(h)
    OUT["C_pass1_outer"] = [str(h[0][0][0][0]), str(h[0][0][-1][1])]
    check(h[0][0][0][0] == Fr(-2026410513289627, 2473247754214400000) and
          h[0][0][-1][1] == Fr(10901674828850017, 8215305382784000000), "pass-1 outer interval (as audited)")
    # pairwise feasibility: all 136 pairs with pair-specific near angles, uniform over the rho-domain
    phi_p, phi_m = frame_m(Fr(1, 50000), 1), frame_m(Fr(1, 50000), -1)
    minpair, minwall = None, None
    for i in range(17):
        for j in range(i + 1, 17):
            A, B = sq[i], sq[j]
            if (i, j) == (3, 15):
                B = unit_square(sq[15].p, phi_m)
            if (i, j) == (7, 15):
                B = unit_square(sq[15].p, phi_p)
            g, n = sat(A, B)
            loss = l1(n) * (disp(i, near) + disp(j, near))
            check(g > ETA and g - loss > 0, "pair %d,%d realizable with margin > 1e-6, uniformly" % (i, j))
            minpair = g if minpair is None else min(minpair, g)
    for R in [unit_square(sq[15].p, phi_p), unit_square(sq[15].p, phi_m)] + sq:
        wm = wall_margin(R, V)
        check(wm >= Fr(187, 25000000), "containment margin >= 187/25000000")
        minwall = wm if minwall is None else min(minwall, wm)
    print("   six forcing/deficit bounds valid for 3 and 7; demands (-,+); kernel empty after %d passes;"
          " 136 pair realizations, min margin %.4e, wall %s" % (len(h), float(minpair), minwall))
    OUT["C_pairs"] = {"min_pair_margin": str(minpair), "min_wall": str(minwall)}


# ------------------------------------------------------------------------------------------------------
def rand_frame_near(u, rho, rng):
    """a genuine rational unit frame within rho (per coordinate) of the rational unit frame u."""
    c, s = u
    m = s / (1 + c)                            # u = frame_m(m) exactly
    check(frame_m(m) == (c, s), "reference frame is frame_m(m)")
    while True:
        dm = Fr(rng.randint(-10 ** 6, 10 ** 6), 10 ** 6) * rho / 4
        f = frame_m(m + dm)
        if abs(f[0] - c) <= rho and abs(f[1] - s) <= rho:
            return f


def part_D(d, sq, near, tilted, nsamp=12, seed=20260924):
    print("D  sampled control (NOT a proof): exact checks at %d random rational poses of the rho-domain" % nsamp)
    rng = random.Random(seed)
    for k in range(nsamp):
        pose = []
        for i in range(17):
            dp = (Fr(rng.randint(-10 ** 6, 10 ** 6), 10 ** 6) * RHO, Fr(rng.randint(-10 ** 6, 10 ** 6), 10 ** 6) * RHO)
            u = sq[i].u if i in near else rand_frame_near(sq[i].u, RHO, rng)
            pose.append(unit_square((sq[i].p[0] + dp[0], sq[i].p[1] + dp[1]), u))
        for i in near:
            for lab, B in bars(pose, i).items():
                for j in range(17):
                    if j != i:
                        check(sat(B, pose[j])[0] > 0, "sampled pose %d: bar %d%s vs %d" % (k, i, lab, j))
        for q in pose:
            check(wall_margin(q, V) > 0, "sampled pose contained")
        for x in range(len(tilted)):
            for y in range(x + 1, len(tilted)):
                check(sat(pose[tilted[x]], pose[tilted[y]])[0] > 0, "sampled tilted pair disjoint")
        check(sat(pose[3], pose[15])[0] < 0 and sat(pose[7], pose[15])[0] < 0, "sampled: angle-0 conflicts persist")
    print("   %d poses: all 320 bar tests, containment and tilted pairs pass; angle-0 conflicts persist" % nsamp)
    OUT["D_samples"] = nsamp


def main():
    d, sq, near, tilted = load()
    part_A(d, sq, near, tilted)
    part_B(d, sq, near, tilted)
    part_C(d, sq, near, tilted)
    part_D(d, sq, near, tilted)
    OUT["n_checks"] = N[0]
    with open(os.path.join(HERE, "ca_cross_results.json"), "w") as fh:
        json.dump(OUT, fh, indent=1, sort_keys=True, default=str)
    print("CA-CROSS EXACT CHECKS PASS %d" % N[0])


if __name__ == "__main__":
    main()
