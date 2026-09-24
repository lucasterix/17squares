"""Exact controls for FC1-RANK; the analytic proof is FC1_RANK.tex.

No test here asserts the existence of a packing with the excluded profiles.
"""
from fractions import Fraction as F
from pathlib import Path
import json

if not __debug__:
    raise RuntimeError("Do not disable assertions")
BASE = Path(__file__).resolve().parent
V = F(11689, 2500)
def width(m):
    return (1+2*m-m*m)/(1+m*m)
def sine(m):
    return 2*m/(1+m*m)

top = [F(7, 80), F(13, 250), F(27, 1000)]
assert top[0] > top[1] > top[2] > F(1, 100)
assert all(m*m+2*m < 1 for m in top)
ws = list(map(width, top))
assert ws[0] > F(2289, 2000)
assert ws[1] > F(5479, 5000)
assert ws[2] > F(21, 20)
bound = 2+sum(1/w for w in ws)
assert bound > V
print("Separate rank thresholds PASS, joint necessary condition violated.")
print("half-angles:", [str(m) for m in top])
print("widths:", [str(w) for w in ws])
print("joint lower bound:", bound)
print("strict excess over V:", bound-V)
for k in range(3, 18):
    ms = top+[F(1, 100)]*(k-3)+[F(0)]*(17-k)
    assert len(ms) == 17
    assert sum(sine(m) > F(1, 64) for m in ms) == k
    assert 2+sum(1/w for w in sorted(map(width, ms), reverse=True)[:3]) == bound
print("Same exact profile obstruction extends to each k=3,...,17.")

source = BASE / "inputs/teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"
d = json.loads(source.read_text())
fr = [(abs(F(q["cos"])), abs(F(q["sin"]))) for q in d["squares"]]
assert len(fr) == 17 and all(c*c+s*s == 1 for c, s in fr)
wid = sorted((c+s for c, s in fr), reverse=True)
lb = 2+sum(1/w for w in wid[:3])
assert lb < F(d["L"]) == V
print("Exact E1V control is not excluded; its rank lower bound is below V.")
print("FC1-RANK CONTROLS PASS (analytic proof is separate).")
