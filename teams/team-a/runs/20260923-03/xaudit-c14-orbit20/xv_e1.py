"""xv_e1.py -- auditor's own E1 negative controls (exact).  Standard library + Fractions only.

(1) Tilt count.  For a square with direction (c, s) (need not be normalised) the unsigned tilt t
    satisfies tan t = min(|c|,|s|)/max(|c|,|s|).  t > 1/64 iff tan t > tan(1/64), and
    1/64 < tan(1/64) <= (1/64)/(1 - (1/64)^2/2)   (sin x <= x, cos x >= 1 - x^2/2, tan x > x).
    E1 is in C14 only if EXACTLY three tilts exceed 1/64.
(2) Lemma S1 on the actual packing: every pair of squares with tilt <= 1/64 must satisfy
    max(|dx|+|dy|/64, |dy|+|dx|/64) >= 1.
(3) Lemma S2 on the actual packing: every (T, A) pair (T tilt > 1/64, A tilt <= 1/64) must satisfy
    max(|u.D|,|v.D|,|Dx|+|Dy|/64,|Dy|+|Dx|/64) >= (1+W)/2, W = w(1-eps^2/2) - |c-a| eps.
(4) The line lemma used by L4 / Lemma W+ (chords >= 1 through cores, disjoint, inside (0,L)) on
    999 vertical and 999 horizontal lines.
(2)-(4) need exact unit directions, so they are run on Team B's exact rational packing at L = V
(git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json, saved by the caller
to a file), after checking c^2 + s^2 = 1 exactly.  An actual packing must pass all of them.
Usage: python3 xv_e1.py CANDIDATE_DATA.json E1_RATIONAL_AT_V.json"""
import json
import sys
from fractions import Fraction as F

import xv_geom as G
import xv_lost as XL

E = F(1, 64)
TLO, THI = E, E / (1 - E * E / 2)


def tilt_class(c, s):
    c, s = abs(F(c)), abs(F(s))
    r = min(c, s) / max(c, s)
    if r > THI:
        return "big"
    if r <= TLO:
        return "small"
    return "undecided"


def main(p1, p2):
    d1 = json.load(open(p1))
    cls = [tilt_class(q["cos"], q["sin"]) for q in d1["squares"]]
    print("E1 (60-digit data): squares %d, tilt > 1/64: %d, <= 1/64: %d, undecided: %d" % (
        len(cls), cls.count("big"), cls.count("small"), cls.count("undecided")))
    assert cls.count("undecided") == 0 and cls.count("big") != 3
    d2 = json.load(open(p2))
    L = F(d2["L"])
    sq = []
    for q in d2["squares"]:
        c, s = F(q["cos"]), F(q["sin"])
        assert c * c + s * s == 1
        sq.append({"z": (F(q["x"]), F(q["y"])), "c": c, "s": s, "cls": tilt_class(c, s)})
    print("E1 rational at L = %s: squares %d, tilt > 1/64: %d" % (L, len(sq), sum(1 for q in sq if q["cls"] == "big")))
    assert all(q["cls"] != "undecided" for q in sq) and sum(1 for q in sq if q["cls"] == "big") != 3
    A = [q for q in sq if q["cls"] == "small"]
    T = [q for q in sq if q["cls"] == "big"]
    # (2) S1
    worst = None
    for i in range(len(A)):
        for j in range(i + 1, len(A)):
            dx, dy = abs(A[i]["z"][0] - A[j]["z"][0]), abs(A[i]["z"][1] - A[j]["z"][1])
            v = max(dx + dy * E, dy + dx * E) - 1
            worst = v if worst is None else min(worst, v)
    print("S1 on E1-at-V: %d A pairs, min slack %.3e" % (len(A) * (len(A) - 1) // 2, float(worst)))
    assert worst >= 0
    # (3) S2: T frame from (c, s) of the actual square; unsigned tilt reduction by quarter turns
    worst = None
    for t in T:
        c, s = t["c"], t["s"]
        u, v = (c, s), (-s, c)                      # edge normals of the actual square
        cu, au = max(abs(c), abs(s)), min(abs(c), abs(s))   # cos, sin of the unsigned tilt
        W = (cu + au) * (1 - E * E / 2) - abs(cu - au) * E
        for a in A:
            Dv = (a["z"][0] - t["z"][0], a["z"][1] - t["z"][1])
            val = max(abs(u[0] * Dv[0] + u[1] * Dv[1]), abs(v[0] * Dv[0] + v[1] * Dv[1]),
                      abs(Dv[0]) + abs(Dv[1]) * E, abs(Dv[1]) + abs(Dv[0]) * E) - (1 + W) / 2
            worst = val if worst is None else min(worst, val)
    print("S2 on E1-at-V: %d (T,A) pairs, min slack %.3e" % (len(T) * len(A), float(worst)))
    assert worst >= 0
    # (4) line lemma: A cores (side s) and T chords, lines x0 = L j/1000
    Ts = [{"z": t["z"], "c": t["c"], "a": t["s"], "u": (t["c"], t["s"]), "v": (-t["s"], t["c"])} for t in T]
    cores = {str(i): a["z"] for i, a in enumerate(A)}
    save = G.V
    XL.G.V = L                                       # container side of this packing (= V here)
    bad = [sum(1 for j in range(1, 1000) if not XL.line_ok(Ts, cores, ax, L * j / 1000)) for ax in (0, 1)]
    XL.G.V = save
    print("line lemma on E1-at-V: infeasible lines x %d, y %d (must be 0)" % tuple(bad))
    assert bad == [0, 0]
    print("XV E1 CONTROL PASS")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
