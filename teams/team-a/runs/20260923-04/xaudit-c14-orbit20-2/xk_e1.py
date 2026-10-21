"""xk_e1.py -- auditor's OWN E1 negative control and row sanity test on an ACTUAL packing (xaudit-c14-orbit20-2).

(1) Tilt count.  E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals) and
Team B's exact rational E1 at L = V (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json,
read here directly with git show) are actual admissible packings with L <= V.  For a square with direction
(C, Sn), r = min(|C|,|Sn|)/max(|C|,|Sn|) = tan(unsigned tilt).  1/64 < tan(1/64) <= (1/64)/cos(1/64) <=
(1/64)/(1 - 1/8192) (sin x <= x, cos x >= 1 - x^2/2), so r > (1/64)/(1-1/8192) certifies tilt > 1/64 and r <= 1/64
certifies tilt <= 1/64.  C14 needs EXACTLY three tilts > 1/64.

(2) Row sanity on Team B's exact E1 at V (c^2 + s^2 = 1 checked exactly): the auditor's row formulas are necessary
conditions for actual square pairs, so on this packing
   - Lemma S1 (aa, 8 options) holds for every pair of squares with tilt <= 1/64,
   - Lemma S2 (ta, 12 options, own K) holds for every (tilted square with tilt in (1/64, pi/4], square with tilt <= 1/64),
   - T-T separation (tt, 8 options) holds for every pair of tilted squares,
   - T vs core (tc, 8 options, core of side s centred at the A centre) holds for every (tilted, A) pair.
Rows are evaluated through xk_verify.Node with degenerate tilt boxes (exact rationals); the tilt of each tilted
square is m = |n_y|/(1 + n_x) for its edge normal n with the largest x-component, sign = sign(n_y), and the kernel's
own frame u must equal n exactly.
Usage: python3 xk_e1.py"""
import json
import os
import subprocess
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xk_verify as XV   # noqa: E402
from xk_core import Tilt, V   # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "../../../../.."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
THR = F(1, 64) / (1 - F(1, 8192))


def load():
    e1 = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
    blob = subprocess.run([GIT, "-C", ROOT, "show", "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                          capture_output=True, check=True).stdout
    import hashlib
    eb = json.loads(blob)
    return e1, eb, hashlib.sha256(blob).hexdigest()


def count(d):
    big = small = und = 0
    for sq in d["squares"]:
        c, s = abs(F(sq["cos"])), abs(F(sq["sin"]))
        r = min(c, s) / max(c, s)
        if r > THR:
            big += 1
        elif r <= F(1, 64):
            small += 1
        else:
            und += 1
    return big, small, und


class Fake:
    """minimal job carrying tilts and a variable layout for XV.Node rows (tt, tc, ta, aa)."""

    def __init__(self, tilts, ncores):
        self.T = tilts
        self.N = len(tilts)
        self.strong = {"aa", "ta"}
        self.cvar = {f"c{q:02d}": 2 * self.N + 2 * q for q in range(ncores)}


def best(node, fam, args, opts):
    return max(node.row(f"{fam}:{args}:{o}")[1] for o in opts)


def main():
    e1, eb, h = load()
    print("Team B E1 at V blob sha256", h)
    for name, d in (("E1 (60-digit)", e1), ("E1 at V (Team B exact)", eb)):
        big, small, und = count(d)
        print(name, "L =", str(d["L"])[:14], "tilts > 1/64:", big, "tilts <= 1/64:", small, "undecided:", und)
        assert und == 0 and len(d["squares"]) == 17 and big != 3
    assert F(eb["L"]) == V
    sq = eb["squares"]
    T, A = [], []
    for q in sq:
        C, Sn = F(q["cos"]), F(q["sin"])
        assert C * C + Sn * Sn == 1
        z = (F(q["x"]), F(q["y"]))
        cands = [(C, Sn), (-C, -Sn), (-Sn, C), (Sn, -C)]
        n = max(cands, key=lambda v: v[0])
        if abs(n[1]) / n[0] <= F(1, 64):
            A.append((z, n))
        else:
            assert abs(n[1]) / n[0] > THR
            sg = 1 if n[1] > 0 else -1
            m = abs(n[1]) / (1 + n[0])
            T.append((z, m, sg, n))
    print("tilted squares:", len(T), " A squares:", len(A), "(all A tilts are exactly 0:", all(a[1] == (1, 0) for a in A), ")")
    tilts = [Tilt(m, m, sg) for (_, m, sg, _) in T]
    for (z, m, sg, n), tl in zip(T, tilts):
        assert tl.u[0] == (n[0], n[0]) and tl.u[1] == (n[1], n[1]), "frame mismatch"
    job = Fake(tilts, len(A))
    zv = []
    for (z, m, sg, n) in T:
        zv += [z[0], z[1]]
    for (z, n) in A:
        zv += [z[0], z[1]]
    node = XV.Node(job, zv, zv)
    keys = sorted(job.cvar)
    s1 = min(best(node, "aa", f"{a}:{b}", [p + x + y for p in "xy" for x in "+-" for y in "+-"]) for a in keys for b in keys if a < b)
    s2 = min(best(node, "ta", f"{i}:{k}", [a + g for a in "uv" for g in "+-"] + [p + x + y for p in "xy" for x in "+-" for y in "+-"])
             for i in range(len(T)) for k in keys)
    tt = min(best(node, "tt", f"{i}:{j}", [f"{o}{k}{g}" for o in (i, j) for k in "uv" for g in ("+1", "-1")])
             for i in range(len(T)) for j in range(i + 1, len(T)))
    tc = min(best(node, "tc", f"{i}:{k}", ["xr", "xl", "yu", "yd", "u+", "u-", "v+", "v-"]) for i in range(len(T)) for k in keys)
    print("min over pairs of best-option slack:  S1 (aa) %.4e   S2 (ta) %.4e   tt %.4e   tc %.4e" % (float(s1), float(s2), float(tt), float(tc)))
    assert s1 >= 0 and s2 >= 0 and tt >= 0 and tc >= 0
    print("XK E1 CONTROL PASS (E1 outside C14; the auditor's aa/ta/tt/tc rows hold on the actual packing E1 at V)")


if __name__ == "__main__":
    main()
