"""wit_analyze.py -- EXACT lost-information analysis of the const-0 si-20 witnesses (task 2).

Own code (imports only geomq.py).  For every COUPLED witness file (T centres, point tilts,
14 core centres) it evaluates, with Fractions, the true constraints of an actual packing that
the relaxation R14 ^ X14 does not contain, each in a form that is NECESSARY for an actual
packing whose T squares and A-square centres are the witness values (proofs: ORBIT20.md):

  REL   relaxation-level sanity: T containment, T-T SAT, T-core SAT (must hold)
  CC    disjointness of the open cores of ALL 91 pairs of A squares (relaxation: chain pairs only)
  S1    A-A separation, tilt <= 1/64:  max(|dx|+|dy|/64, |dy|+|dx|/64) >= 1       (all pairs)
  S2    T vs FULL A square, any A tilt <= 1/64 (Lemma S2)
  S3    full A chords on lines (chord >= 1 containing the core chord) -- exact 1-D test on a
        rational grid of vertical and horizontal lines (every infeasible line is an exact proof)
  S4    third T square: exact box cover showing that no point of [1/2, V-1/2]^2 has distance
        >= 1/2 from the two T squares and the 14 cores (then no unit square of any tilt fits)

For DECOUPLED witnesses (no core positions) only REL is evaluated here; their extension is
treated by ext_decoupled.py.
Usage: python3 wit_analyze.py [--grid N] [--depth D] FILE...   (prints one block per file)."""
import json
import os
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import geomq as G          # noqa: E402

KEYS = ["00", "01", "02", "03", "10", "12", "13", "20", "21", "23", "30", "31", "32", "33"]  # holes 11, 22


def load(path):
    w = json.load(open(path))
    assert w["si"] == 20
    Z = [Q(x) for x in w["centres_abs"]]
    N = len(w["cells"])
    Ts = [G.tsq(Z[2 * i], Z[2 * i + 1], Q(w["m"][i]), w["signs"][i]) for i in range(N)]
    cores = None
    if w["coupled"]:
        assert len(Z) == 2 * N + 28
        cores = {k: (Z[2 * N + 2 * q], Z[2 * N + 2 * q + 1]) for q, k in enumerate(KEYS)}
    return w, Ts, cores


def cover_disk(Ts, cores, depth):
    """box cover of [1/2, V-1/2]^2: a box is 'killed' if some obstacle O (a T square or a core)
    has dist(p, O) < 1/2 at all 4 box corners (dist to a convex set is convex, so then < 1/2 on
    the whole box).  Returns list of surviving boxes at max depth."""
    obst = []
    for T in Ts:
        obst.append(("T", T))
    for k, C in cores.items():
        obst.append(("C", ((C[0] - G.s / 2, C[1] - G.s / 2), (C[0] + G.s / 2, C[1] + G.s / 2))))
    q = Q(1, 4)

    def d2(p, o):
        if o[0] == "T":
            return G.dist2_point_T(p, o[1])
        return G.dist2_point_box(p, o[1][0], o[1][1])

    survivors = []
    stats = [0]

    def rec(lo, hi, dep):
        stats[0] += 1
        corners = [(lo[0], lo[1]), (lo[0], hi[1]), (hi[0], lo[1]), (hi[0], hi[1])]
        for o in obst:
            if all(d2(p, o) < q for p in corners):
                return
        if dep >= depth:
            survivors.append((lo, hi))
            return
        mx = (lo[0] + hi[0]) / 2
        my = (lo[1] + hi[1]) / 2
        for a0, a1 in ((lo[0], mx), (mx, hi[0])):
            for b0, b1 in ((lo[1], my), (my, hi[1])):
                rec((a0, b0), (a1, b1), dep + 1)
    rec((G.HALF, G.HALF), (G.V - G.HALF, G.V - G.HALF), 0)
    return survivors, stats[0]


def analyze(path, grid, depth):
    w, Ts, cores = load(path)
    name = os.path.basename(path)
    print("==", name, "cells", w["cells"], "signs", w["signs"], "coupled", w["coupled"])
    rel = [("contain", i, G.contain(T)) for i, T in enumerate(Ts)]
    rel += [("TT", 0, G.sat_tt(Ts[0], Ts[1]))]
    if cores:
        rel += [("TC", (i, k), G.sat_tcore(T, C)) for i, T in enumerate(Ts) for k, C in cores.items()]
    bad = [r for r in rel if r[2] < 0]
    print("  REL: %d checks, min slack %.3e, violations %d" % (len(rel), float(min(r[2] for r in rel)), len(bad)))
    out = {"file": name, "REL_viol": len(bad)}
    if not cores:
        return out
    pairs = [(a, b) for i, a in enumerate(KEYS) for b in KEYS[i + 1:]]
    cc = [(a, b, G.core_core(cores[a], cores[b])) for a, b in pairs]
    cc_bad = [(a, b, v) for a, b, v in cc if v < 0]
    print("  CC : core pairs overlapping:", [(a, b, "%.5f" % float(v)) for a, b, v in cc_bad])
    s1 = [(a, b, G.aa_nec(cores[a], cores[b])) for a, b in pairs]
    s1_bad = [(a, b, v) for a, b, v in s1 if v < 0]
    print("  S1 : A-A separation violated:", [(a, b, "%.5f" % float(v)) for a, b, v in s1_bad])
    s2 = [(i, k, G.ta_nec(T, C)) for i, T in enumerate(Ts) for k, C in cores.items()]
    s2_bad = [(i, k, v) for i, k, v in s2 if v < 0]
    print("  S2 : T vs full A violated:", [(i, k, "%.5f" % float(v)) for i, k, v in s2_bad])
    s3_bad = []
    for axis in (0, 1):
        for j in range(1, grid):
            x0 = G.V * j / grid
            ok, det = G.line_feasible(x0, axis, Ts, cores)
            if not ok:
                s3_bad.append((axis, x0, det))
    byax = {0: [b for b in s3_bad if b[0] == 0], 1: [b for b in s3_bad if b[0] == 1]}
    for ax in (0, 1):
        L = byax[ax]
        if L:
            print("  S3 : %s lines infeasible: %d of %d; range [%.4f, %.4f]; first reason %s" % (
                "vertical" if ax == 0 else "horizontal", len(L), grid - 1, float(L[0][1]), float(L[-1][1]), L[0][2]))
        else:
            print("  S3 : %s lines: all %d feasible" % ("vertical" if ax == 0 else "horizontal", grid - 1))
    surv, nb = cover_disk(Ts, cores, depth)
    if surv:
        xs = [float(b[0][0]) for b in surv] + [float(b[1][0]) for b in surv]
        ys = [float(b[0][1]) for b in surv] + [float(b[1][1]) for b in surv]
        print("  S4 : %d surviving boxes at depth %d (%d boxes visited); hull x [%.4f,%.4f] y [%.4f,%.4f]" % (
            len(surv), depth, nb, min(xs), max(xs), min(ys), max(ys)))
    else:
        print("  S4 : NO point of [1/2,V-1/2]^2 has clearance >= 1/2 (cover complete, %d boxes): no third square fits" % nb)
    out.update({"CC": [(a, b, str(v)) for a, b, v in cc_bad], "S1": [(a, b, str(v)) for a, b, v in s1_bad],
                "S2": [(i, k, str(v)) for i, k, v in s2_bad], "S3_infeasible_lines": len(s3_bad),
                "S3_example": (s3_bad[0][0], str(s3_bad[0][1])) if s3_bad else None,
                "S4_surviving_boxes": len(surv)})
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    grid, depth = 2000, 9
    if "--grid" in args:
        k = args.index("--grid")
        grid = int(args[k + 1])
        del args[k:k + 2]
    if "--depth" in args:
        k = args.index("--depth")
        depth = int(args[k + 1])
        del args[k:k + 2]
    res = [analyze(p, grid, depth) for p in args]
    if os.environ.get("WIT_JSON"):
        with open(os.environ["WIT_JSON"], "w") as fh:
            json.dump(res, fh, indent=1)
