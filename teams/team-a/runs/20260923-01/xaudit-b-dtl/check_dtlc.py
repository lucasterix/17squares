"""Team A exact replay of TEAM-B-R01-DTLC witnesses (own kernel, no Team B code).

Replay (from the worktree root):
  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtlc.py
Expected last line: DTLC-REPLAY: ALL EXPECTATIONS MET
"""
import json
import os
import sys
from fractions import Fraction as Fr
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rperp_kernel import Config, load_config, square_vertices  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
INP = os.path.join(HERE, "inputs")

results = {}
fails = []


def expect(name, cond):
    print(("  ok   " if cond else "  FAIL ") + name)
    if not cond:
        fails.append(name)


def fmt(x):
    return "%.6g" % float(x)  # display only


def run_rperp(tag, cfg, want_R4):
    r1, m1 = cfg.check_R1()
    r2, w2, nl = cfg.check_R2()
    r3, bad3 = cfg.check_R3()
    r4, w4 = cfg.check_R4()
    print("%s: L=%s R1=%s (min clearance %s) R2=%s (%d one-sided limits; max G with S>0: %s at n=%s) "
          "R3=%s (%d bad pairs) R4=%s (min slack %s at n=%s t~%s)" % (
              tag, cfg.L, r1, fmt(m1), r2, nl, fmt(w2[0]), w2[1], r3, len(bad3), r4, fmt(w4[0]), w4[1], fmt(w4[2])))
    results[tag] = dict(R1=r1, R1_min_clearance=str(m1), R2=r2, R2_worst_G=fmt(w2[0]), R3=r3,
                        R4=r4, R4_min_slack=fmt(w4[0]), R4_at=[list(w4[1]), fmt(w4[2])])
    return r1, r2, r3, r4, w4


def signed_variants_overlap(cfg):
    tilted = [i for i, q in enumerate(cfg.sq) if q[3] != 0]
    n_over = 0
    example = None
    for mask in product((1, -1), repeat=len(tilted)):
        polys = list(cfg.polys)
        for sgn, i in zip(mask, tilted):
            cx, cy, c, s = cfg.sq[i]
            polys[i] = square_vertices(cx, cy, c, sgn * s)
        bad = cfg.overlapping_pairs(polys, first_only=True)
        if bad:
            n_over += 1
            if all(m == 1 for m in mask):
                example = bad[0]
    return len(tilted), n_over, example


def e1_angles():
    d = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
    return [(Fr(q["cos"]), Fr(q["sin"])) for q in d["squares"]], Fr(d["L"])


def max_angle_diff_deg_bound(cfg, e1cs):
    """Rigorous upper bound on max_i |theta_W,i - theta_E1,i| in degrees.
    x = angle difference; s = sin x = sW cE - cW sE, cos x = cW cE + sW sE > 0
    => |x| < pi/2 and |x| = arcsin|s| <= |s|/sqrt(1-s^2).  We return the
    smallest D in a grid 1e-4 deg with (|s|/sqrt(1-s^2)) * 180/pi <= D certified
    via s^2/(1-s^2) <= (D*pi_lo/180)^2 with pi_lo = 314159/100000 < pi."""
    pi_lo = Fr(314159, 100000)
    worst = Fr(0)
    for (cx, cy, c, s), (ce, se) in zip(cfg.sq, e1cs):
        sn = s * ce - c * se
        cs = c * ce + s * se
        assert cs > 0
        r = sn * sn / (1 - sn * sn)
        worst = max(worst, r)
    D = Fr(0)
    while (D * pi_lo / 180) ** 2 < worst:
        D += Fr(1, 10000)
    return D


def main():
    print("== Witness 1 (R1-R3 claimed at L=93/20; R4 claimed to FAIL)")
    w1 = load_config(os.path.join(INP, "witness_E1class_L465.json"))
    expect("witness1 L == 93/20", w1.L == Fr(93, 20))
    r1, r2, r3, r4, w4 = run_rperp("witness1", w1, False)
    expect("witness1 R1", r1)
    expect("witness1 R2 (continuum, 4 directions)", r2)
    expect("witness1 R3 (octagon interiors disjoint, 136 pairs)", r3)
    expect("witness1 R4 fails (as producer states)", not r4)
    nt, nover, ex = signed_variants_overlap(w1)
    print("  witness1: %d tilted squares; %d of %d sign variants have an overlapping pair; stored signs e.g. %s"
          % (nt, nover, 2 ** nt, ex))
    expect("witness1 not a packing for all 2^7 sign variants", nt == 7 and nover == 128)

    print("== Witness 2 (R1-R4 claimed at L=233/50)")
    w2 = load_config(os.path.join(INP, "witness_E1class_anchored.json"))
    expect("witness2 L == 233/50", w2.L == Fr(233, 50))
    r1, r2, r3, r4, w4 = run_rperp("witness2", w2, True)
    expect("witness2 R1", r1)
    expect("witness2 R2", r2)
    expect("witness2 R3", r3)
    expect("witness2 R4 (anchored)", r4)
    nt, nover, ex = signed_variants_overlap(w2)
    print("  witness2: %d of %d sign variants overlap; stored signs e.g. %s" % (nover, 2 ** nt, ex))
    expect("witness2 not a packing for all 2^7 sign variants", nt == 7 and nover == 128)

    print("== Tilt vector versus E1 (index-matched, same signs as stored)")
    e1cs, UL = e1_angles()
    for tag, w in (("witness1", w1), ("witness2", w2)):
        D = max_angle_diff_deg_bound(w, e1cs)
        print("  %s: max |theta_W - theta_E1| <= %s deg (certified grid bound)" % (tag, fmt(D)))
        results[tag]["max_angle_diff_deg_upper"] = str(D)
        expect("%s tilts within 0.0187 deg of E1's" % tag, D <= Fr(187, 10000))
    same = all(a[2:] == b[2:] for a, b in zip(w1.sq, w2.sq))
    expect("both witnesses share one signed tilt vector", same)
    expect("93/20 < 233/50 < U (U > 4.6755)", Fr(93, 20) < Fr(233, 50) < Fr(46755, 10000) < UL)

    print("== Mandatory negative control: E1-derived exact packings at L=V (must satisfy everything)")
    for fn in ("e1_rational_at_V.json", "e1v_certificate.json"):
        cfg = load_config(os.path.join(INP, fn))
        expect("%s L == V" % fn, cfg.L == Fr(11689, 2500))
        bad = cfg.overlapping_pairs()
        expect("%s is interior-disjoint (actual packing)" % fn, not bad)
        r1, r2, r3, r4, w4 = run_rperp(fn, cfg, True)
        expect("%s satisfies R1-R4" % fn, r1 and r2 and r3 and r4)

    print("== Checker negative controls (perturbations must be rejected)")
    sq = list(w1.sq)
    c_small = Config(Fr(93, 20) - Fr(1, 1000), sq)
    expect("shrinking L by 1e-3 (> min clearance 3.56e-4) breaks R1", not c_small.check_R1()[0])
    # move square 0 halfway toward square 8
    (x0, y0, c0, s0), (x8, y8, _, _) = sq[0], sq[8]
    sq2 = list(sq)
    sq2[0] = (x0 + (x8 - x0) / 2, y0 + (y8 - y0) / 2, c0, s0)
    expect("moving square 0 halfway to square 8 breaks R3", not Config(w1.L, sq2).check_R3()[0])
    # duplicate-in-row control: replace a tilted square by an axis square at an occupied axis-square centre shift
    sq3 = list(sq)
    ax = [i for i, q in enumerate(sq) if q[3] == 0]
    i, j = ax[0], ax[1]
    sq3[j] = (sq[i][0] + Fr(1, 2), sq[i][1], Fr(1), Fr(0))
    c3 = Config(w1.L, sq3)
    expect("overlapping axis squares break R2 or R3", not (c3.check_R2()[0] and c3.check_R3()[0]))

    with open(os.path.join(HERE, "check_dtlc_output.json"), "w") as f:
        json.dump(results, f, indent=1, sort_keys=True)
    if fails:
        print("DTLC-REPLAY: FAILURES: %s" % fails)
        sys.exit(1)
    print("DTLC-REPLAY: ALL EXPECTATIONS MET")


if __name__ == "__main__":
    main()
