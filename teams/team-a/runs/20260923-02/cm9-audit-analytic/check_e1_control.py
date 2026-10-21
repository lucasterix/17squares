#!/usr/bin/env python3
"""Mandatory negative control for CM9: the actual packing E1 (side U < V) and
Team B's exact rational packing at L = V must NOT be excluded by CM9, i.e. each
must contain a square of width > W = 2289/2000 (tilt > 9 degrees).

Author: Team A auditor cm9-audit-analytic.  Exact rationals only.
Inputs (read-only):
  archive/legacy_workspace/candidate_data.json   (60-digit decimals read as exact rationals)
  git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json
Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-analytic/check_e1_control.py
"""
from fractions import Fraction as F
import json
import subprocess
import sys

if not __debug__:
    sys.exit("refusing to run with -O")

V = F(11689, 2500)
W = F(2289, 2000)
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"


def report(name, data):
    L = F(data["L"])
    widths = [abs(F(sq["cos"])) + abs(F(sq["sin"])) for sq in data["squares"]]
    assert len(widths) == 17
    big = [w for w in widths if w > W]
    small_max = max([w for w in widths if w <= W], default=None)
    assert L <= V, "control applies only at L <= V"
    assert big, name + ": all widths <= W -- CM9 would be REFUTED"
    print("%s: L=%.12f <= V; %d/17 squares have width > W (max width %.6f);"
          " widths <= W: %d, their max %.6f"
          % (name, float(L), len(big), float(max(widths)), 17 - len(big),
             float(small_max) if small_max is not None else float("nan")))


with open("archive/legacy_workspace/candidate_data.json") as fh:
    report("E1 (candidate_data.json, side U)", json.load(fh))
raw = subprocess.run([GIT, "show", "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                     check=True, capture_output=True, text=True).stdout
report("Team B rational E1 at L=V (49d4f23)", json.loads(raw))

# ---- lemma-level controls on the exact rational packing at L = V ------------
import random
from check_geometry_core import vertices, actual_chord, chain_from_boxes
tb = json.loads(raw)
sq = [(F(t["x"]), F(t["y"]), F(t["cos"]), F(t["sin"])) for t in tb["squares"]]
assert all(c * c + s * s == 1 for (_, _, c, s) in sq), "exact rotations"
widths = [abs(c) + abs(s) for (_, _, c, s) in sq]
# (i) Lemma chain on an actual packing: a five-chain exists and its length bound holds
for axis in (0, 1):
    boxes = [((x, y)[axis], (x, y)[1 - axis], 1 / w) for (x, y, _, _), w in zip(sq, widths)]
    ch = chain_from_boxes(boxes)
    if ch is None:
        continue
    ax, idx = ch
    cs = sorted(idx, key=lambda i: boxes[i][0] if ax == 0 else boxes[i][1])
    cen = [(boxes[i][0] if ax == 0 else boxes[i][1]) for i in cs]
    bb = [boxes[i][2] for i in cs]
    ww = [widths[i] for i in cs]
    for k in range(4):
        assert cen[k + 1] - cen[k] >= (bb[k] + bb[k + 1]) / 2
    Lb = (ww[0] + bb[0]) / 2 + bb[1] + bb[2] + bb[3] + (ww[4] + bb[4]) / 2
    assert Lb <= F(tb["L"])
    print("Lemma chain on the L=V packing (frame axis %d, chain axis %d): five-chain found,"
          " length bound %.6f <= L" % (axis, ax, float(Lb)))
# (ii) Lemma mass for every square of width <= W, with random admissible probes,
#      and per-line totals <= V (disjoint interiors)
E = (W - 1) ** 2 / 2
q = 1 - E - F(1, 10**6)
rng = random.Random(7)
nmass = 0
for trial in range(300):
    q1 = q + F(rng.randrange(1, 10**6), 10**6) * q
    q2 = q1 + F(rng.randrange(1, 10**6), 10**6) * q
    if not (q2 < V - q and V - q - q2 <= q):
        continue
    probes = [q, q1, q2, V - q]
    for axis in (0, 1):
        tot_line = [F(0)] * 4
        for (x, y, c, s), w in zip(sq, widths):
            px, py = (x, y) if axis == 0 else (y, x)
            cc, ss = (c, s) if axis == 0 else (s, c)  # reflection in the diagonal
            vs = vertices(px, py, cc, ss)
            ch = [actual_chord(t, vs) for t in probes]
            for j in range(4):
                tot_line[j] += ch[j]
            if w <= W:
                assert sum(ch) >= 1
                nmass += 1
        assert all(t <= V for t in tot_line)
print("Lemma mass on the L=V packing: %d square/probe-set cases, all >= 1; per-line totals <= V" % nmass)
print("E1_NEGATIVE_CONTROL_PASS (CM9 does not exclude either actual packing)")
