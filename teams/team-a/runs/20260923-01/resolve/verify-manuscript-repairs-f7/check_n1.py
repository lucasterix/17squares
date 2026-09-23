"""Exact checks for the resolution of objection N1 (SOLUTION.tex line 1336).

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f7/check_n1.py

All arithmetic is fractions.Fraction.  Section G is a deterministic grid sample
(labelled COMPUTED sample); it illustrates, and does not replace, the analytic
proof of the One-band containment written in REPORT.txt.  Nothing is imported
from producer, auditor or resolver code.  SOLUTION.tex is opened read-only.
"""
from fractions import Fraction as F
import hashlib, json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 6))
results = []


def check(name, cond):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name)


# ---------------------------------------------------------------- A. constants
L0 = F(11689, 2500)
s = F(3937, 4000)
d = L0 - 4 * s
g = L0 - 4                      # gamma
D = s + d
h = s - d
check("A1 d = 3693/5000", d == F(3693, 5000))
check("A2 gamma = 1689/2500", g == F(1689, 2500))
check("A3 D = 34457/20000", D == F(34457, 20000))
check("A4 0 < d < s (bands nonempty, h > 0)", 0 < d < s)
check("A5 4s < L0 < 5s", 4 * s < L0 < 5 * s)
check("A6 4 + gamma = L0 (forced column / row budget)", 4 + g == L0)
check("A7 D - 2d = h (Distinct columns)", D - 2 * d == h)
check("A8 (gamma+d)^2 < 2, hence f_j >= sqrt2 - gamma > d", (g + d) ** 2 < 2)
check("A9 gamma > sqrt2 - 1 i.e. (gamma+1)^2 > 2", (g + 1) ** 2 > 2)

# ---------------------------------------- B. complement of J = U C_k in (0,L0)
bands = [(k * s + d, (k + 1) * s) for k in range(4)]
gaps = [(F(0), d)] + [(k * s, k * s + d) for k in range(1, 4)] + [(4 * s, L0)]
check("B1 last gap is [4s, 4s+d] = [4s, L0]", 4 * s + d == L0)
check("B2 each of the five gaps has length d", all(b - a == d for a, b in gaps))
seq = []
for k in range(4):
    seq += [gaps[k], bands[k]]
seq.append(gaps[4])
check("B3 gaps and bands tile [0,L0] in order, meeting only at endpoints",
      seq[0][0] == 0 and seq[-1][1] == L0 and all(seq[i][1] == seq[i + 1][0] for i in range(len(seq) - 1)))


def meets(a, b, c, e):
    """open (a,b) meets open (c,e)"""
    return max(a, c) < min(b, e)


def bands_met(a, b):
    return [k for k, (c, e) in enumerate(bands) if meets(a, b, c, e)]


# --------------------------------------------- C. insufficiency illustration
# Two unit squares, same orientation, frame (24/25, 7/25).  They satisfy
# f1+f2 > D and the SECOND alternative of thm:twoangle, yet A_1, A_2 meet
# different bands and A_1', A_2' meet different bands.  This is NOT a packing
# satisfying Hypothesis hyp:fifteen (only two squares); it shows that the
# facts of line 1336 are not consequences of the displayed conclusion of
# thm:twoangle and need the Hypothesis through the steps of its proof.
c, sn = F(24, 25), F(7, 25)
check("C1 frame is exact: c^2 + s^2 = 1", c * c + sn * sn == 1)
w = c + sn                                  # w(tau) = cos tau + sin tau
f = w - g * (w * w - 1)                      # f_gamma(tau)
check("C2 w = 31/25", w == F(31, 25))
p12 = (1 + 1) / (2 * w)                      # relative angle 0: w(0) = 1
check("C3 f1+f2 > D  (the regime of line 1336)", 2 * f > D)
check("C4 f1+f2+2 p12 <= 2D  (second alternative of thm:twoangle holds)", 2 * f + 2 * p12 <= 2 * D)
centres = [(F(1), F(1)), (F(29, 10), F(29, 10))]
u, v = (c, sn), (-sn, c)


def vertices(x, y):
    return [(x + (e1 * u[0] + e2 * v[0]) / 2, y + (e1 * u[1] + e2 * v[1]) / 2)
            for e1 in (1, -1) for e2 in (1, -1)]


check("C5 both squares inside [0,L0]^2 (all vertices, exact)",
      all(0 <= X <= L0 and 0 <= Y <= L0 for (x, y) in centres for (X, Y) in vertices(x, y)))
xs = [min(X for X, _ in vertices(*cc)) for cc in centres], [max(X for X, _ in vertices(*cc)) for cc in centres]
check("C6 x-projection half-width equals w/2", all(max(X for X, _ in vertices(*cc)) - cc[0] == w / 2 for cc in centres))
check("C7 disjoint interiors: x-projections [x-w/2,x+w/2] are disjoint", centres[1][0] - centres[0][0] >= w)
A = [(x - f / 2, x + f / 2) for (x, y) in centres]
Ap = [(y - f / 2, y + f / 2) for (x, y) in centres]
check("C8 A_1 meets exactly band C_0", bands_met(*A[0]) == [0])
check("C9 A_2 meets exactly band C_2", bands_met(*A[1]) == [2])
check("C10 A_1' meets exactly C_0 and A_2' exactly C_2 (no common r)",
      bands_met(*Ap[0]) == [0] and bands_met(*Ap[1]) == [2])
print("   info: f =", f, "~", float(f), "; 2f-D =", 2 * f - D, "; 2D-2f-2p12 =", 2 * D - 2 * f - 2 * p12)

# ------------------------------------- D. One-band containment, exact sample
# Deterministic grid (COMPUTED sample, not a proof): every open (a,b) with
# 0 <= a < b <= L0, b-a > d, endpoints on a 1/400 grid (plus L0), meets some
# band; if it meets exactly one band C_k then a >= ks and b <= (k+1)s+d.
grid = [F(i, 400) for i in range(0, int(L0 * 400) + 1)] + [L0]
n_int = n_one = bad_meet = bad_cont = 0
for i, a in enumerate(grid):
    for b in grid[i + 1:]:
        if b - a <= d or b - a > 2:
            continue
        n_int += 1
        km = bands_met(a, b)
        if not km:
            bad_meet += 1
        if len(km) == 1:
            n_one += 1
            k = km[0]
            if not (a >= k * s and b <= (k + 1) * s + d):
                bad_cont += 1
check("D1 grid: every interval of length in (d,2] meets a band (%d intervals)" % n_int, bad_meet == 0)
check("D2 grid: one-band intervals lie in [ks,(k+1)s+d] (%d intervals)" % n_one, bad_cont == 0)

# --------------------------------------------- E. manuscript structure (read-only)
path = os.path.join(ROOT, "archive", "legacy_workspace", "SOLUTION.tex")
raw = open(path, "rb").read()
check("E1 SOLUTION.tex sha256 as cited",
      hashlib.sha256(raw).hexdigest() == "abaf43c9a5badce728197292a5e6ec76ea0d947bddab52151f58e6de25e17916")
lines = raw.decode("utf-8").splitlines()
thm = next(i for i, t in enumerate(lines) if "\\label{thm:twoangle}" in t)
end = next(i for i in range(thm, len(lines)) if "\\end{proof}" in lines[i])
stmt = "\n".join(lines[thm:next(i for i in range(thm, end) if "\\end{theorem}" in lines[i])])
proof = "\n".join(lines[thm:end + 1])
check("E2 statement of thm:twoangle mentions no band C_k, no A_j, no A_j'",
      "C_" not in stmt and "A_" not in stmt)
for step in ["Transposition", "Forced column", "One band", "Phase intervals", "Distinct columns", "Centre box"]:
    check("E3 proof of thm:twoangle has step \\emph{%s}" % step, ("\\emph{%s.}" % step) in proof)
check("E4 line 1336 reads 'by that theorem'", "by that theorem" in lines[1335])

# --------------------------------------------- F. E1 negative control
# E1 lies outside Hypothesis hyp:fifteen (fewer than fifteen tilts <= 1/64), so
# the step under review (whose scope is that Hypothesis) says nothing about E1.
e1 = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
big = 0
for q in e1["squares"]:
    cc, ss = abs(F(q["cos"])), abs(F(q["sin"]))
    m = min(cc, ss)
    # sin(tilt) = m / sqrt(c^2+s^2) > 1/64 implies tilt > arcsin(1/64) >= 1/64
    if 64 * 64 * m * m > cc * cc + ss * ss:
        big += 1
print("   info: E1 squares with tilt > 1/64 rad (exact sufficient test):", big, "of", len(e1["squares"]))
check("F1 E1 has at most 14 squares of tilt <= 1/64, so it is outside hyp:fifteen", len(e1["squares"]) - big <= 14)

nf = sum(1 for _, ok in results if not ok)
print("SUMMARY: %d checks, %d FAIL" % (len(results), nf))
sys.exit(1 if nf else 0)
