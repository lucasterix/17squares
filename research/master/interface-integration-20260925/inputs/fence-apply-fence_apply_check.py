#!/usr/bin/env python3
"""fence-apply (A-019 part 2): exact checks for applying FULL-COLUMN-FENCE to the si12 (0102,0102;-,-)
consumer on the tilt box I_7 x I_8.  Fraction arithmetic only; no floats in any assertion.

Inputs (immutable): premise_check_output.json of notch-consumer at commit 57d0ea53 (sha256 cf3b6ea3...3279),
read with `git show`, for the exact typing boxes Z(I_7), Z(I_8) and the 28-rectangle XR band structure.

Replay (from the worktree root; never with -O):
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260925-03/fence-apply/fence_apply_check.py
Expected first line: PASS fence-apply exact checks
"""
import hashlib
import json
import subprocess
import sys
from fractions import Fraction as Fr

assert __debug__, "never run with -O"
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
SRC = "57d0ea53:teams/team-a/runs/20260924-20/notch-consumer/premise_check_output.json"
SHA = "cf3b6ea33075b5077774789595531d967097f91911da85e3b088f5e8bf903279"

raw = subprocess.run([GIT, "show", SRC], capture_output=True, check=True).stdout
assert hashlib.sha256(raw).hexdigest() == SHA
data = json.loads(raw)
OUT = {"input": SRC, "input_sha256": SHA}

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
HALF = Fr(1, 2)
assert D == Fr(3693, 5000)
assert (D + 2) ** 2 < 8                      # d < 2 sqrt2 - 2: fence gives <= 1 non-owner centre per strip

Z = {}
for j in ("7", "8"):
    b = data["typing_boxes"][j]
    Z[j] = (tuple(Fr(v) for v in b["x"]), tuple(Fr(v) for v in b["y"]))
xlo = min(Z[j][0][0] for j in Z); xhi = max(Z[j][0][1] for j in Z)
ylo = min(Z[j][1][0] for j in Z); yhi = max(Z[j][1][1] for j in Z)

# 1. Full bands of the model (4 XR rectangles = 4 tokens, no hole) and the fence line sets C_k.
bands = data["xr_structure"]["bands"]
full = [(b["axis"], b["band"]) for b in bands if b["n_rect"] == 4]
assert sorted(full) == [("h", 0), ("h", 3), ("v", 2), ("v", 3)]
for b in bands:
    k = b["band"]
    assert (Fr(b["edge"][0]), Fr(b["edge"][1])) == (k * S + D, (k + 1) * S)
OUT["full_bands"] = full

# 2. Which fence strips can contain a T-centre (T0 in Z(I_7), T1 in Z(I_8))?
#    Line X in C_k = (kS+D, (k+1)S).  Left/lower strip (X-1/2, X); right/upper strip (X, X+1/2).
reach = {}
for axis, k in full:
    lo, hi = (xlo, xhi) if axis == "v" else (ylo, yhi)
    cmin, cmax = k * S + D, (k + 1) * S
    # left strip reachable iff some centre coordinate c in [lo,hi] has c < X and c > X - 1/2 for some X in C_k
    left = hi > cmin - HALF and lo < cmax
    right = hi > cmin and lo < cmax + HALF
    reach[f"{axis}{k}"] = {"left_or_lower": left, "right_or_upper": right}
OUT["strip_reachable"] = reach
assert reach == {"h0": {"left_or_lower": False, "right_or_upper": False},
                 "h3": {"left_or_lower": True, "right_or_upper": False},
                 "v2": {"left_or_lower": True, "right_or_upper": False},
                 "v3": {"left_or_lower": False, "right_or_upper": False}}
TV2 = 2 * S + D - HALF
TH3 = 3 * S + D - HALF
assert TV2 == Fr(22071, 10000) and TH3 == Fr(63827, 20000)
assert xhi < 2 * S + D and yhi < 3 * S + D         # every T-centre is left of / below every line of C_2 / C_3
OUT["F_V2_threshold"] = str(TV2)
OUT["F_H3_threshold"] = str(TH3)

# 3. Pair rows F-V2 and F-H3 versus the model's T0-T1 interior-disjointness row.
#    F-V2 region: x0, x1 in (TV2, xhi], y0, y1 in [ylo, yhi].  Incircles (radius 1/2) overlap if dist^2 < 1.
dx = xhi - TV2; dy = yhi - ylo
cert_v2 = dx * dx + dy * dy
assert dx > 0 and cert_v2 < 1
dx2 = xhi - xlo; dy2 = yhi - TH3
cert_h3 = dx2 * dx2 + dy2 * dy2
assert dy2 > 0 and cert_h3 < 1
OUT["F_V2_sup_dist2"] = str(cert_v2)
OUT["F_V2_sup_dist2_margin"] = str(1 - cert_v2)
OUT["F_H3_sup_dist2"] = str(cert_h3)
OUT["F_H3_sup_dist2_margin"] = str(1 - cert_h3)

# 4. Single-centre content: fence single rows project to "chord in an anchor window" (Lemma NX-F);
#    every XR window of a full band lies inside an anchor window.
for b in bands:
    if b["n_rect"] != 4:
        continue
    anchor_windows = [(Fr(0), D)] + [((i + 1) * S, (i + 1) * S + D) for i in range(3)] + [(4 * S, V)]
    xr_windows = [(Fr(w[0]), Fr(w[1])) for w in b["windows"]]
    assert len(xr_windows) == 5
    for (a, c), (p, q) in zip(xr_windows, anchor_windows):
        assert p <= a < c <= q, (b["axis"], b["band"], a, c, p, q)
        assert c - a < D
OUT["xr_windows_inside_anchor_windows"] = True

# 5. Missing interface: non-owner tokens whose centres can enter the reachable strips.
#    column-1 token (1,l): centre x = S + delta + S/2, delta in [0,D]; in (X-1/2, X) for some X in C_2 iff x > TV2.
tok_v2 = TV2 - Fr(3, 2) * S
tok_h3 = TH3 - Fr(5, 2) * S                   # row-2 token (k,2): centre y = 2S + eps + S/2
assert tok_v2 == tok_h3 == Fr(29229, 40000) and 0 < tok_v2 < D
assert Fr(3, 2) * S + D < 2 * S + D            # such a token centre is always left of the line
OUT["token_offset_threshold"] = str(tok_v2)
OUT["token_offset_window"] = [str(tok_v2), str(D)]

# 6. Control: an exact T0,T1 centre pair at the extreme corners of the F-V2 region really has distance < 1
#    (so the model's T0-T1 row rejects it), and a single T-centre in the F-V2 strip is NOT excluded by the fence.
c0 = (TV2 + Fr(1, 10 ** 6), ylo); c1 = (xhi, yhi)
d2 = (c0[0] - c1[0]) ** 2 + (c0[1] - c1[1]) ** 2
assert d2 < 1
OUT["control_corner_pair_dist2"] = str(d2)
assert Fr(141421357, 10 ** 8) ** 2 > 2          # sqrt2 - 1 < 41421357/10^8
assert Fr(41421357, 10 ** 8) < D                 # (1) with t=1, e=0 is satisfiable: the fence never excludes one centre
OUT["single_centre_not_excluded"] = True

json.dump(OUT, open(__file__.replace("fence_apply_check.py", "fence_apply_check_output.json"), "w"), indent=1)
print("PASS fence-apply exact checks")
print("F-V2 sup dist^2 ~", float(cert_v2), " F-H3 sup dist^2 ~", float(cert_h3), "(floats: display only)")
