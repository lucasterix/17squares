"""Task 5: exact checks of the constants at the TKPG/TA1 -> downstream
interfaces (SC1, family C's R / A-JOINT, STRUCT, A-CORE).  The mapping of
statements used vs statements proved is in REPORT.md (table); this file
checks only the arithmetic that the interface table relies on.

Own code; nothing imported from any producer.
Replay: /opt/homebrew/bin/python3 check_task5_interfaces.py
"""
import json
import sys
from fractions import Fraction as F

from kernel import V, S, D_, GAMMA, DD, H, SQRT2_LO, SQRT2_HI, f_of_w

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), str(detail)))
    print(("PASS " if cond else "FAIL ") + name + ("  " + str(detail) if detail else ""))


# SC1 cor:tilts constants (uses TA1 S3: f >= sqrt2 - gamma, f decreasing)
q2 = F(141421356, 10 ** 8)
check("SC1(a) interface: q2 = 141421356/10^8 < sqrt2", q2 * q2 < 2)
check("SC1(a): f(1041/1000) + q2 - gamma - D = 571691/2500000000 > 0",
      f_of_w(F(1041, 1000)) + q2 - GAMMA - DD == F(571691, 2500000000))
check("SC1(b): 2 f(6311/5000) - D = 2727731/31250000000 > 0",
      2 * f_of_w(F(6311, 5000)) - DD == F(2727731, 31250000000))

# boundary-column lemma (master r2 review; used by family C (T2)):
# (w + f_gamma)/2 - 1 = (w-1)(1 - gamma (w+1)/2), and gamma (w+1) <= gamma (sqrt2+1) < 2
ok = True
for w in [F(1), F(11, 10), F(5, 4), F(7, 5), SQRT2_LO, SQRT2_HI]:
    if (w + f_of_w(w)) / 2 - 1 != (w - 1) * (1 - GAMMA * (w + 1) / 2):
        ok = False
check("boundary-column identity (w+f)/2 - 1 = (w-1)(1-gamma(w+1)/2) (polynomial of degree 2, "
      "checked at 6 > 3 points => identity)", ok)
check("boundary-column sign: gamma (sqrt2 + 1) < 2, so sup A >= 1 > s for a column-0 square",
      GAMMA * (SQRT2_HI + 1) < 2 and 1 > S)

# A-CORE Lemma 4: F <= D and f >= sqrt2-gamma give f_j <= D - (sqrt2 - gamma) = s - eps
check("A-CORE Lemma 4 identity: D - (sqrt2 - gamma) = s - (sqrt2 - gamma - d) (exact algebra)",
      DD + GAMMA == S + GAMMA + D_)

# joint budgets (family C R1/R2, A-CORE JB, STRUCT Theorem X): six (resp. five) disjoint
# open chords in (0,V), four (resp. three) of length >= 1
check("full-line budget: V - 4 = gamma; missing-line budget: V - 3 = gamma + 1",
      V - 4 == GAMMA and V - 3 == GAMMA + 1)

# STRUCT/Prop G margin input from TA1 S3: f >= sqrt2 - gamma > d
check("STRUCT Prop G input: sqrt2 - gamma - d > 0 (TA1 S3)", SQRT2_LO - GAMMA - D_ > 0)

npass = sum(1 for r in results if r[1])
print(f"SUMMARY {npass}/{len(results)} PASS")
json.dump({"checks": [{"name": n, "pass": p, "detail": d} for n, p, d in results],
           "summary": f"{npass}/{len(results)}"},
          open("task5_interfaces.json", "w"), indent=1)
sys.exit(0 if npass == len(results) else 1)
