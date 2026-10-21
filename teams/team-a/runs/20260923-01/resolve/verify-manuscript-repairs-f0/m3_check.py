#!/usr/bin/env python3
"""Exact checks for the resolution of finding M3 (verify-manuscript-repairs).

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f0/m3_check.py

Standard library only. Every decision is an exact comparison of Fractions or integers.
Never run with python -O: the checks are assertions.

Read-only inputs, all inside the worktree:
  archive/legacy_workspace/SOLUTION.tex                      (target text)
  archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B/cert_k*r*.jsonl
      (SC1 certificate leaves: read as DATA only. No producer code is imported or run.)
  archive/legacy_workspace/candidate_data.json               (E1, negative control)
  teams/team-a/runs/20260923-01/resolve/verify-manuscript-repairs-f0/REPLACEMENT_M3.tex

Parts:
  A  constants of the manuscript
  B  the two inequalities of thm:twoangle are not exclusive (exact frames)
  C  interval level: one common band is compatible with f1+f2<=D (no converse of "Distinct columns")
  D  certificate scope: every leaf labelled F<=D has exact f1max+f2max<=D; every OK leaf has f1max+f2max>D
  E  E1 negative control: E1 is not in Hypothesis fifteen (N = 7 >= 3)
  F  target text anchoring and downstream uses of the removed claim
  G  structural LaTeX check of the replacement text (both the auditor's and the recommended variant)
"""
import glob
import hashlib
import json
import re
from fractions import Fraction as Fr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
SOL = ROOT / "archive/legacy_workspace/SOLUTION.tex"
CERT = ROOT / "archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B"
E1 = ROOT / "archive/legacy_workspace/candidate_data.json"
REPL = Path(__file__).resolve().parent / "REPLACEMENT_M3.tex"

n_pass = 0


def ok(cond, msg):
    global n_pass
    if not cond:
        raise SystemExit("FAIL: " + msg)
    n_pass += 1
    print("PASS", msg)


# ---------------------------------------------------------------- A: constants
L0 = Fr(11689, 2500)
s = Fr(3937, 4000)
d = L0 - 4 * s
gam = L0 - 4
D = s + d
ok(d == Fr(3693, 5000) and gam == Fr(1689, 2500) and D == Fr(34457, 20000),
   "A1 d=3693/5000, gamma=1689/2500, D=s+d=34457/20000")
ok((gam + d) ** 2 < 2 and 2 * gam > 1, "A2 (gamma+d)^2<2 (so sqrt2-gamma>d) and 2gamma>1")


def f_of_w(w):
    return w - gam * (w * w - 1)


def W(c, sn):
    return abs(c) + abs(sn)


# ------------------------------------ B: the two alternatives are not exclusive
# Frame (21/29, 20/29) is exact: 21^2+20^2 = 29^2.
c1, s1 = Fr(21, 29), Fr(20, 29)
ok(c1 * c1 + s1 * s1 == 1, "B0 (21/29,20/29) is a unit frame")
w1 = W(c1, s1)  # 41/29
fw = f_of_w(w1)
# B1: equal orientations; relative angle 0, so W(Delta)=1.
p12_eq = (1 + Fr(1)) / (2 * w1)
first_B1 = 2 * fw <= D
second_B1 = 2 * fw + 2 * p12_eq <= 2 * D
ok(first_B1 and second_B1,
   "B1 frames (21/29,20/29) twice: f1+f2=%s<=D and f1+f2+2p12<=2D (slack %.6f, %.6f)"
   % (2 * fw, float(D - 2 * fw), float(2 * D - 2 * fw - 2 * p12_eq)))
# B2: frames (21/29, +-20/29) (those of the M5 pair); relative angle 2*theta1.
cD = c1 * c1 - s1 * s1          # cos(2 theta1) = 41/841
sD = 2 * c1 * s1                # sin(2 theta1) = 840/841
ok(cD * cD + sD * sD == 1, "B2a relative frame (41/841, 840/841) is a unit frame")
p12_pm = (1 + W(cD, sD)) / (2 * w1)
ok(2 * fw <= D and 2 * fw + 2 * p12_pm <= 2 * D,
   "B2 frames (21/29,+-20/29): f1+f2<=D and f1+f2+2p12<=2D (slack %.6f)"
   % float(2 * D - 2 * fw - 2 * p12_pm))
# B3: sanity. The lower bound f >= sqrt2-gamma > d used by "One band": here f > d.
ok(fw > d, "B3 f(41/29)=%s > d (so A_j meets a band)" % fw)

# ---------------------- C: one common band is compatible with f1+f2 <= D (interval level)
k = 1
f1 = f2 = fw
A1 = (k * s, k * s + f1)                   # open interval, centre k s + f1/2
A2 = ((k + 1) * s + d - f2, (k + 1) * s + d)  # open interval, centre (k+1)s+d-f2/2


def band(j):
    return (j * s + d, (j + 1) * s)        # C_j, open


def meets(I, J):  # two open intervals
    return max(I[0], J[0]) < min(I[1], J[1])


for name, A in (("A1", A1), ("A2", A2)):
    ok(k * s <= A[0] and A[1] <= (k + 1) * s + d, "C1 %s inside [ks,(k+1)s+d]" % name)
    met = [j for j in range(4) if meets(A, band(j))]
    ok(met == [k], "C2 %s meets exactly the band C_%d" % (name, k))
    ok(A[0] > 0 and A[1] < L0, "C3 %s inside (0,L0)" % name)
ok(f1 + f2 <= D, "C4 same band with f1+f2 <= D (interval data only; not a packing)")
T1 = (max(A1[0], band(k)[0]) - k * s, min(A1[1], band(k)[1]) - k * s)
T2 = (max(A2[0], band(k)[0]) - k * s, min(A2[1], band(k)[1]) - k * s)
ok(d <= T1[0] < T1[1] <= s and d <= T2[0] < T2[1] <= s,
   "C5 phase intervals T1=(%.5f,%.5f), T2=(%.5f,%.5f) are nonempty open subintervals of I"
   % tuple(float(v) for v in (*T1, *T2)))

# ------------------------------------------------------ D: certificate scope
U = Fr(41422, 10 ** 5)


def w_of_u(u):
    """|cos th|+|sin th| for th = 2 atan(u), |u| <= U < 1: exact rational."""
    u = abs(u)
    return (1 - u * u + 2 * u) / (1 + u * u)


def wmin_box(lo, hi):
    """Exact minimum of w over u in [lo,hi]. w is unimodal in |u| on [0,U]
    (increasing up to tan(pi/8), decreasing after), so the minimum over an
    interval of |u| values is at one of its ends; if 0 is in [lo,hi] it is w(0)=1."""
    if lo <= 0 <= hi:
        return Fr(1)
    return min(w_of_u(lo), w_of_u(hi))


# f is decreasing in w on [1, sqrt2] because f'(w) = 1-2 gamma w <= 1-2gamma < 0.
files = sorted(glob.glob(str(CERT / "cert_k*r*.jsonl")))
ok(len(files) == 16, "D0 sixteen certificate files (one per cell)")
cnt = {"OK": 0, "F<=D": 0}
bad = 0
straddle_hint = 0
for fn in files:
    for line in open(fn):
        o = json.loads(line)
        u1 = [Fr(x) for x in o["u1"]]
        u2 = [Fr(x) for x in o["u2"]]
        assert -U <= u1[0] < u1[1] <= U and -U <= u2[0] < u2[1] <= U
        Fmax = f_of_w(wmin_box(*u1)) + f_of_w(wmin_box(*u2))
        st = o["status"]
        cnt[st] += 1
        if st == "F<=D":
            if not (Fmax <= D and o["margin"] is None):
                bad += 1
        elif st == "OK":
            if not Fmax > D:
                bad += 1
        else:
            bad += 1
ok(cnt == {"OK": 13336, "F<=D": 2784} and bad == 0,
   "D1 13336 OK leaves have exact f1max+f2max>D; all 2784 F<=D leaves have f1max+f2max<=D "
   "and no margin (nothing is certified there)")

# ------------------------------------------------------ E: E1 negative control
e1 = json.load(open(E1))
Lb = Fr(e1["L"])
ok(Lb < L0, "E0 E1 side U=%s... < L0 (E1 fits in [0,L0]^2)" % e1["L"][:12])
# tan(1/64) < 2/64 = 1/32 (tan x < 2x for 0<x<1). Tilt tau in [0,pi/4] has
# tan tau = min(|c|,|s|)/max(|c|,|s|). Ratio 0 means tilt 0; ratio > 1/32 means tilt > 1/64.
N = 0
for q in e1["squares"]:
    c, sn = abs(Fr(q["cos"])), abs(Fr(q["sin"]))
    ratio = min(c, sn) / max(c, sn)
    assert ratio == 0 or ratio > Fr(1, 32), "undecided tilt"
    N += ratio > Fr(1, 32)
ok(len(e1["squares"]) == 17 and N == 7,
   "E1 E1 has N=7 squares of tilt >1/64 (10 axis-parallel), so Hypothesis fifteen fails for it;"
   " the M3 repair only weakens text and excludes nothing")

# ------------------------------------- F: target anchoring and downstream uses
raw = SOL.read_bytes()
print("INFO SOLUTION.tex sha256", hashlib.sha256(raw).hexdigest())
lines = raw.decode("utf-8").split("\n")
ok(lines[1298].startswith(r"\subsection{The same-cell alternative never occurs}\label{sec:samecell}"),
   "F1 line 1299 is the M3 title")
ok(lines[1300].startswith(r"Theorem~\ref{thm:twoangle} leaves two alternatives.")
   and "never realised" in lines[1301] and "full columns and rows." in lines[1302],
   "F2 lines 1301-1303 are the M3 paragraph")
hits = [i + 1 for i, t in enumerate(lines)
        if re.search(r"never (realised|realized|occurs)|same-cell alternative", t)]
ok(hits == [1299, 1302], "F3 the stronger claim occurs only at lines 1299 and 1302 (%s)" % hits)
uses = [i + 1 for i, t in enumerate(lines) if "sec:samecell" in t or "same-cell" in t]
print("INFO lines mentioning sec:samecell or same-cell:", uses)
ok(set(uses) <= {1299, 1339, 1391}, "F4 other mentions are the two titles defined via f1+f2>D")
ok("$f_1+f_2>D$; by that theorem" in lines[1335],
   "F5 the standing assumption at line 1336 is f1+f2>D (regime = f1+f2>D)")

# ------------------------------------------- G: structural LaTeX check
labels = set(re.findall(r"\\label\{([^}]*)\}", raw.decode("utf-8")))


def tex_check(name, txt):
    body = "\n".join(l for l in txt.split("\n") if not l.lstrip().startswith("%"))
    depth = 0
    for ch in body:
        depth += (ch == "{") - (ch == "}")
        assert depth >= 0
    ok(depth == 0, "G1 %s: braces balanced" % name)
    ok(body.count("$") % 2 == 0, "G2 %s: $ balanced" % name)
    refs = re.findall(r"\\ref\{([^}]*)\}", body)
    ok(refs and all(r in labels for r in refs), "G3 %s: refs %s all defined" % (name, sorted(set(refs))))
    lab = re.findall(r"\\label\{([^}]*)\}", body)
    ok(lab == ["sec:samecell"], "G4 %s: keeps the single label sec:samecell" % name)
    ok("never realised" not in body and "never occurs" not in body, "G5 %s: stronger claim removed" % name)


AUDITOR = r"""\subsection{The branch $f_1+f_2>D$ is empty}\label{sec:samecell}
Theorem~\ref{thm:twoangle} leaves two alternatives. We now show that the regime $f_1+f_2>D$, which we call
the \emph{same-cell regime}, is empty. Hence $f_1+f_2\le D$ always, and the second alternative is never needed.
In that regime, by the proof of Theorem~\ref{thm:twoangle}, both fat intervals meet one common band and both
centres are confined to one cell. This section does not exclude configurations whose fat intervals meet a
common band while $f_1+f_2\le D$. The argument uses one more consequence of full columns and rows."""
tex_check("auditor text", AUDITOR)
tex_check("recommended text", REPL.read_text())
ok(sum(1 for l in lines if r"\label{sec:samecell}" in l) == 1, "G6 sec:samecell labelled once in SOLUTION.tex")

print("ALL %d CHECKS PASS" % n_pass)
