"""Task 4: negative controls and extremal (tight) configurations.

 N1. E1 (legacy 60-digit decimals, read as exact rationals) and Team B's
     exact rational packing at L = V (commit 49d4f23) are OUTSIDE the
     fifteen-near-axis class: count unsigned tilts <= 1/64 with a rigorous
     enclosure of sin(1/64).
 N2. Known relaxation witnesses (PAIR-WITNESS pair, family-C N1 near miss,
     family-C s'-witness) against TA1: exact f_i, F, ALT1/ALT2 slacks; at the
     alternative scale s' the step "f > d" of TA1 fails (as it must).
 T1. ALT1 is attained: exact configuration with columns 1 and 2, F = D,
     abutting forced-phase intervals T_1 = (d, f1), T_2 = (f1, s); the second
     tilt is defined by the intermediate value theorem (rational bracket).
 T2. ALT2 is attained in the limit: the equal-tilt, equal-orientation pair
     touching along the diagonal satisfies f1+f2+2p12 = 2D exactly at the
     root w* of f(w)+1/w = D; an exact rational Pythagorean configuration
     with w - w* ~ 2e-7 satisfies every premise of TA1's proof with ALT2
     slack ~1e-7.  Informational: that configuration is then tested against
     the pinned rectangles of cor:pin / SC1 (expected to fail; SC1 claims
     the F > D regime is empty).

Own code; nothing imported from any producer.  Producer JSON files are read
as DATA only (coordinates).
Replay: /opt/homebrew/bin/python3 check_task4_controls.py   (from this directory)
"""
import json
import os
import subprocess
import sys
from fractions import Fraction as F

from kernel import (V, S, D_, GAMMA, DD, H, SQRT2_LO, SQRT2_HI, Sq, chord_len,
                    sat_gap, sat_gap_rect, in_container, f_of_w, pyth, sin_encl)

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
results = []
out = {}


def check(name, cond, detail=""):
    results.append((name, bool(cond), str(detail)))
    print(("PASS " if cond else "FAIL ") + name + ("  " + str(detail) if detail else ""))


def reduced(c, a):
    x, y = abs(c), abs(a)
    return (max(x, y), min(x, y))


SIN_LO, SIN_HI = sin_encl(F(1, 64))


def classify(c, a):
    """'near' if unsigned tilt <= 1/64, 'far' if > 1/64, rigorous for
    non-normalised (c,a): sin(tilt) = min(|c|,|a|)/sqrt(c^2+a^2)."""
    m = min(abs(c), abs(a))
    n2 = c * c + a * a
    if m * m <= SIN_LO * SIN_LO * n2:
        return "near"
    if m * m > SIN_HI * SIN_HI * n2:
        return "far"
    return "undecided"


# ------------------------------------------------------------------ N1
e1 = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
L_e1 = F(e1["L"])
cls = [classify(F(q["cos"]), F(q["sin"])) for q in e1["squares"]]
near = [i for i, c in enumerate(cls) if c == "near"]
check("N1a. E1 (legacy decimals): L < V", L_e1 < V, float(V - L_e1))
check("N1b. E1: exactly 10 squares with tilt <= 1/64, none undecided -> outside the class",
      len(near) == 10 and "undecided" not in cls and len(cls) == 17, near)
out["E1_near_axis_indices"] = near

tb = json.loads(subprocess.check_output(
    [GIT, "-C", ROOT, "show",
     "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"]))
L_tb = F(tb["L"])
unit = all(F(q["cos"]) ** 2 + F(q["sin"]) ** 2 == 1 for q in tb["squares"])
cls_tb = [classify(F(q["cos"]), F(q["sin"])) for q in tb["squares"]]
near_tb = [i for i, c in enumerate(cls_tb) if c == "near"]
check("N1c. Team B rational packing (49d4f23): L = V, exact unit frames",
      L_tb == V and unit and len(cls_tb) == 17)
check("N1d. Team B rational packing: 10 near-axis squares (< 15) -> outside the class",
      len(near_tb) == 10 and "undecided" not in cls_tb, near_tb)
# its eight remaining 'far' tilts: the smallest w among them (for the record)
wmin = min(reduced(F(q["cos"]), F(q["sin"]))[0] + reduced(F(q["cos"]), F(q["sin"]))[1]
           for q, c in zip(tb["squares"], cls_tb) if c == "far")
out["TeamB_rational_min_far_width"] = str(wmin)


# ------------------------------------------------------------------ N2
def p12(Q1, Q2):
    cD = Q1.c * Q2.c + Q1.a * Q2.a
    sD = Q1.a * Q2.c - Q1.c * Q2.a
    return (1 + abs(cD) + abs(sD)) / (2 * max(Q1.w, Q2.w))


def ta1(Q1, Q2, gamma=GAMMA, D=DD):
    f1, f2 = f_of_w(Q1.w, gamma), f_of_w(Q2.w, gamma)
    return f1, f2, D - f1 - f2, 2 * D - f1 - f2 - 2 * p12(Q1, Q2)


A = "archive/packing17_proof_7pc6f5x7/"
pw = json.load(open(os.path.join(ROOT, A + "reviews/master_parallel_audit_r2_20260922/phase_witness_certificate.json")))
Q1 = Sq(F(pw["single"]["centre"][0]), F(pw["single"]["centre"][1]), F(pw["single"]["u"][0]), F(pw["single"]["u"][1]))
Q2 = Sq(F(pw["reflected"]["centre"][0]), F(pw["reflected"]["centre"][1]), F(pw["reflected"]["u"][0]), F(pw["reflected"]["u"][1]))
f1, f2, s1, s2 = ta1(Q1, Q2)
check("N2a. PAIR-WITNESS (distinct columns 1,2): disjoint, in container, ALT1 holds (F < D) "
      "-> consistent with TA1 (distinct columns need F <= D)",
      sat_gap(Q1, Q2)[0] >= 0 and in_container(Q1) and in_container(Q2) and s1 > 0, float(s1))
nm = json.load(open(os.path.join(ROOT, A + "responses/r3_20260922/family-C/nearmiss_N1.json")))["config_N1"]
Q1 = Sq(F(nm["z1"][0]), F(nm["z1"][1]), F(nm["u1"][0]), F(nm["u1"][1]))
Q2 = Sq(F(nm["z2"][0]), F(nm["z2"][1]), F(nm["u2"][0]), F(nm["u2"][1]))
f1, f2, s1, s2 = ta1(Q1, Q2)
check("N2b. family-C N1 near miss: ALT1 holds (F < D); f2 - d = 67403/4851125000 > 0 (only by ~eps)",
      s1 > 0 and f2 - D_ == F(67403, 4851125000), (float(s1), str(f2 - D_)))
aw = json.load(open(os.path.join(ROOT, A + "responses/r3_20260922/family-C/altscale_witness.json")))
sp = F(aw["scale"]["s_prime"])
dp = V - 4 * sp
Q1 = Sq(F(aw["Q1"]["z"][0]), F(aw["Q1"]["z"][1]), F(aw["Q1"]["u"][0]), F(aw["Q1"]["u"][1]))
Q2 = Sq(F(aw["Q2"]["z"][0]), F(aw["Q2"]["z"][1]), F(aw["Q2"]["u"][0]), F(aw["Q2"]["u"][1]))
f1, f2, s1, s2 = ta1(Q1, Q2, GAMMA, sp + dp)
check("N2c. s'-witness (scale s' = 12303/12500): gamma + d' > sqrt2 and f2 < d', so TA1's step "
      "'A meets J' fails there; TA1 is claimed only at s = 3937/4000",
      (GAMMA + dp) ** 2 > 2 and f2 < dp, (str(GAMMA + dp), float(dp - f2)))

# ------------------------------------------------------------------ T1: ALT1 tight
c1, a1 = reduced(*pyth(9, 1))            # 2 atan(1/9), about 12.68 deg
Qw1 = c1 + a1
f1 = f_of_w(Qw1)
f2 = DD - f1                              # required, exactly rational
# IVT: f is continuous and strictly decreasing on [1, sqrt2]; bracket w2 with f(w2) = f2
lo, hi = F(1), SQRT2_LO
assert f_of_w(lo) > f2 > f_of_w(hi)
for _ in range(60):
    mid = (lo + hi) / 2
    if f_of_w(mid) > f2:
        lo = mid
    else:
        hi = mid
w2_lo, w2_hi = lo, hi
check("T1a. ALT1 tight: f2 := D - f1 lies in (sqrt2-gamma, 1), so a tilt t2 with f(w(t2)) = f2 exists "
      "(IVT, w2 in a rational bracket of width 2^-60)",
      SQRT2_HI - GAMMA < f2 < 1 and f_of_w(w2_lo) >= f2 >= f_of_w(w2_hi) and w2_hi - w2_lo <= F(1, 2 ** 59),
      (float(w2_lo), float(w2_hi)))
k1, k2, r = 1, 2, 1
x1 = k1 * S + f1 / 2                      # A_1 = (s, s+f1), left-aligned in its cell
x2 = (k2 + 1) * S + D_ - f2 / 2          # A_2 right-aligned in its cell
y = r * S + DD / 2
A1 = (x1 - f1 / 2, x1 + f1 / 2)
A2 = (x2 - f2 / 2, x2 + f2 / 2)
T1 = (max(A1[0], k1 * S + D_) - k1 * S, min(A1[1], (k1 + 1) * S) - k1 * S)
T2 = (max(A2[0], k2 * S + D_) - k2 * S, min(A2[1], (k2 + 1) * S) - k2 * S)
ok = (A1[0] == k1 * S and A2[1] == (k2 + 1) * S + D_ and f1 < S and f2 < S
      and T1 == (D_, f1) and T2 == (f1, S) and f1 + f2 == DD)
# the two squares (any orientation for square 2, width <= w2_hi) are disjoint by
# x-separation, and lie in the container
sep = x2 - x1 - (Qw1 + w2_hi) / 2
cont = (x1 - Qw1 / 2 >= 0 and x2 + w2_hi / 2 <= V and y - SQRT2_HI / 2 >= 0 and y + SQRT2_HI / 2 <= V)
# A'_i inside the row cell [rs, rs + D]
rowok = all(r * S <= y - f / 2 and y + f / 2 <= r * S + DD for f in (f1, f2))
check("T1b. ALT1 tight configuration: F = D exactly, T_1 = (d,f1), T_2 = (f1,s) abut, "
      "kappa = 1 then 2 (nondecreasing), squares disjoint (x-gap) and in the container",
      ok and sep > 0 and cont and rowok, (float(f1), float(sep)))
out["T1"] = {"frame1": [str(c1), str(a1)], "f1": str(f1), "f2": str(f2),
             "w2_bracket": [str(w2_lo), str(w2_hi)], "x1": str(x1), "x2": str(x2), "y": str(y)}

# ------------------------------------------------------------------ T2: ALT2 tight
g = lambda w: f_of_w(w) + 1 / w - DD
lo, hi = F(121, 100), F(1211, 1000)
assert g(lo) > 0 > g(hi)
for _ in range(80):
    mid = (lo + hi) / 2
    if g(mid) > 0:
        lo = mid
    else:
        hi = mid
check("T2a. w* (root of f(w) + 1/w = D) in (121/100, 1211/1000); g decreasing, unique root",
      F(121, 100) < lo < hi < F(1211, 1000) and 2 * GAMMA > 1, float(lo))
c, a = reduced(*pyth(2614, 317))
Qt = Sq(0, 0, c, a)
w = Qt.w
check("T2b. Pythagorean frame (2614,317): w - w* in (0, 3e-7)", 0 < w - hi and w - lo < F(3, 10 ** 7),
      float(w - hi))
f = f_of_w(w)
tight = []
for (k, rr, sign) in [(1, 1, 1), (1, 1, -1), (2, 2, 1), (1, 2, -1)]:
    # sign +1: frame (c,a) normal (c,a) in the first quadrant -> diagonal displacement
    # sign -1: frame (c,-a) normal (c,-a) -> anti-diagonal displacement
    if sign == 1:
        z1 = (k * S + f / 2, rr * S + f / 2)
        z2 = (z1[0] + 1 / w, z1[1] + 1 / w)
    else:
        z1 = (k * S + f / 2, rr * S + DD - f / 2)
        z2 = (z1[0] + 1 / w, z1[1] - 1 / w)
    Q1 = Sq(z1[0], z1[1], c, sign * a)
    Q2 = Sq(z2[0], z2[1], c, sign * a)
    gap, nrm = sat_gap(Q1, Q2)
    fa, fb, s1, s2 = ta1(Q1, Q2)
    # premises of TA1's proof in the F > D branch
    cellx = all(k * S <= q.X - f / 2 and q.X + f / 2 <= (k + 1) * S + D_ for q in (Q1, Q2))
    celly = all(rr * S <= q.Y - f / 2 and q.Y + f / 2 <= rr * S + DD for q in (Q1, Q2))
    prem = (gap == 0 and s1 < 0 and s2 >= 0 and cellx and celly
            and in_container(Q1) and in_container(Q2))
    # pinned rectangles (SC1's individual conditions): C_k' x B_i (k' != k), B_i x C_l (l != r)
    fails = []
    for j, q in ((1, Q1), (2, Q2)):
        for kk in range(4):
            for i in range(4):
                if kk != k and sat_gap_rect(q, kk * S + D_, (kk + 1) * S, i + GAMMA, i + 1) < 0:
                    fails.append(f"Q{j}:C{kk}xB{i}")
                if kk != rr and sat_gap_rect(q, i + GAMMA, i + 1, kk * S + D_, (kk + 1) * S) < 0:
                    fails.append(f"Q{j}:B{i}xC{kk}")
    tight.append({"cell": [k, rr], "sign": sign, "alt2_slack": str(s2),
                  "alt1_slack": str(s1), "premises_ok": prem, "pinned_failures": fails})
    check(f"T2c. ALT2 near-tight config cell ({k},{rr}), sign {sign:+d}: touching (SAT gap 0), "
          f"F > D, ALT2 slack {float(s2):.2e} >= 0, fat intervals in the common cell, in container",
          prem and s2 < F(1, 10 ** 6), float(s2))
    check(f"T2d. (informational, consistent with SC1) the same config violates pinned rectangles: "
          f"{len(fails)} failures", len(fails) > 0, fails[:4])
out["T2"] = {"frame": [str(c), str(a)], "w": str(w), "f": str(f), "wstar_bracket": [str(lo), str(hi)],
             "configs": tight}

npass = sum(1 for r in results if r[1])
print(f"SUMMARY {npass}/{len(results)} PASS")
out["checks"] = [{"name": n, "pass": p, "detail": d} for n, p, d in results]
out["summary"] = f"{npass}/{len(results)}"
json.dump(out, open("task4_controls.json", "w"), indent=1)
sys.exit(0 if npass == len(results) else 1)
