#!/usr/bin/env python3
"""Reads the producer's certificate.json at 04b96a7 AS DATA (no producer code is
imported or run) and compares its certified row with the auditor's own exact
recomputation.  Informational consistency check of the master artifact; the
audit's evidence is check_constants.py, which never reads this file.

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-analytic/check_certificate_data.py
"""
from fractions import Fraction as F
import json, subprocess, sys
if not __debug__:
    sys.exit("refusing to run with -O")
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
raw = subprocess.run([GIT, "show", "04b96a7:research/master/chain-chord-mass-20260922/certificate.json"],
                     check=True, capture_output=True, text=True).stdout
cert = json.loads(raw)["certificate"]
V, W, eps = F(11689, 2500), F(2289, 2000), F(1, 10**6)
b = 1 / W; E = (W - 1) ** 2 / 2; q = 1 - E - eps; G = V - 2 - 2 * b; w0 = 1 / G
D = max(V - 1 - F(5, 2) * b - q, G / 2); T = W * W - 1; B = (6 * W - 2 * V + 4 * q) / T
mine = {"V": V, "W": W, "epsilon": eps, "b": b, "E": E, "q": q, "G": G, "w0": w0, "D": D, "T": T,
        "pinned_mass_lower": B}
# auditor's interpretation of each named margin (each must be > 0)
margins = {"width_above_one": W - 1, "width_below_sqrt2_squared": 2 - W * W,
           "strict_wall_offset": eps, "probe_inside": q, "probe_order": 1 - q,
           "pin_width_above_one": 1 - G, "pin_width_interval": W - w0,
           "outer_probe_gap": 2 * q - (V - 1 - 2 * b), "middle_probe_gap": q - (V - 2 - b) / 2,
           "positive_pin_chords": W - 2 * D, "width_comparison": w0 * W + 1 - 2 * D * (w0 + W),
           "mass_surplus": B - (4 * V - 14)}
for k, v in mine.items():
    assert F(cert[k]) == v, k
for k, v in margins.items():
    assert F(cert["margins"][k]) == v and v > 0, k
assert set(cert["margins"]) == set(margins)
print("CERTIFICATE_DATA_CONSISTENT (%d values, %d margins match the auditor's recomputation)"
      % (len(mine), len(margins)))
