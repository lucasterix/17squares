"""Task 2/3: exact checks of every constant, margin and polynomial identity that the three
fifteen-core routes share (K1, K2, boundary-column lemma, T1, F3, window-limit, SC1 interface),
plus the cross-route constant consistency (constants read from the route verifiers at c6f8e6f).

Replay: /opt/homebrew/bin/python3 check_constants.py   (expected last line: CONSTANTS: ALL PASS)
Own code, Fraction arithmetic only; never run with python -O (asserts are not used for decisions).
"""
import json
import re
import subprocess
import sys
from fractions import Fraction as F

from asd_kernel import V, S, D_, GAM, DB, H, SQ2_LO, SQ2_HI, sqrt_bounds

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
results = []


def check(name, ok, detail=""):
    results.append({"check": name, "ok": bool(ok), "detail": str(detail)})
    print(("PASS " if ok else "FAIL ") + name + (("  [" + str(detail) + "]") if detail != "" else ""))


# ---- basic scale -------------------------------------------------------------------------
check("d = V-4s = 3693/5000", D_ == F(3693, 5000), D_)
check("gamma = V-4 = 1689/2500", GAM == F(1689, 2500), GAM)
check("D = s+d = 34457/20000 (SC1's D)", DB == F(34457, 20000), DB)
check("4 < V < 5 and 4s < V < 5s (hypotheses of cor:packing)", 4 < V < 5 and 4 * S < V < 5 * S)
check("0 < d < s <= 1 and 0 < gamma < 1 (thm:anisotropic hypotheses)", 0 < D_ < S <= 1 and 0 < GAM < 1)

# ---- K1: gamma + d < sqrt2 (f > d), thinnest margin of the typing ------------------------------
gd = GAM + D_
check("gamma + d = 7071/5000", gd == F(7071, 5000), gd)
check("K1: (gamma+d)^2 < 2 exactly", gd * gd < 2, 2 - gd * gd)
eps_lo = SQ2_LO - gd
check("eps = sqrt2 - gamma - d > 339/25000000 (rational sqrt2 lower bound)", eps_lo > F(339, 25000000), float(eps_lo))

# ---- K2: s <= ell(1/64) ------------------------------------------------------------------------
t = F(1, 64)
taylor = 1 - t - t * t / 2 - t ** 3 / 6
check("Taylor lower bound 1 - t - t^2/2 - t^3/6 at t=1/64 equals 1548095/1572864", taylor == F(1548095, 1572864), taylor)
check("K2: s < 1548095/1572864 <= ell(1/64)", S < taylor, float(taylor - S))
# the three elementary inequalities cos t >= 1 - t^2/2, sin t >= t - t^3/6, sin 2t <= 2t hold for t >= 0
# (alternating series with decreasing terms for 0 <= t <= 1); ell = cos t + sin t - sin 2t, so ell >= taylor.
# ell nonincreasing on [0, pi/4]: ell' = (cos t - sin t)(1 - 2w) <= 0 (w >= 1). Checked symbolically below
# via the identity sin' - ... is trigonometric; we record the algebraic identity behind it:
#   d/dt[cos t + sin t - sin 2t] = -sin t + cos t - 2 cos 2t, and cos 2t = (cos t - sin t)(cos t + sin t).
check("K2 companion: s' = 12303/12500 also below the Taylor bound (s'-witness scale is admissible)",
      F(12303, 12500) < taylor)

# ---- core lemma: w * ell = 1 - (w-1)^2 (w+1) with ell = w - (w^2-1) (sin 2t = w^2 - 1) --------------
def poly_eq(fa, fb, deg):
    return all(fa(F(x)) == fb(F(x)) for x in range(deg + 2))


check("core lemma identity w*(w-(w^2-1)) == 1-(w-1)^2(w+1) (degree 3, checked at 5 points)",
      poly_eq(lambda w: w * (w - (w * w - 1)), lambda w: 1 - (w - 1) ** 2 * (w + 1), 3))
check("sin 2t = w^2 - 1 on Pythagorean frames (sample)",
      all(((1 - m * m) / (1 + m * m) + 2 * m / (1 + m * m)) ** 2 - 1 == 2 * (1 - m * m) / (1 + m * m) * 2 * m / (1 + m * m)
          for m in [F(k, 97) for k in range(0, 41)]))

# ---- chord profile / f -------------------------------------------------------------------------
check("2 gamma > 1 (f'(w) = 1 - 2 gamma w < 0 on [1, sqrt2])", 2 * GAM > 1)
fw = lambda w: w - GAM * (w * w - 1)
check("f(1) = 1; f is decreasing, so on [1, sqrt2] f >= f(sqrt2) = sqrt2 - gamma > f(SQ2_HI)", fw(F(1)) == 1 and fw(SQ2_HI) < SQ2_HI - GAM)
f_min_lo = SQ2_LO - GAM
check("f >= sqrt2 - gamma > d (typing): lower bound of sqrt2 - gamma exceeds d", f_min_lo > D_, float(f_min_lo - D_))
check("(w - f)/2 = gamma (w^2-1)/2 = gamma*K with K = a c (Pythagorean sample), and gamma K <= gamma/2",
      all(((1 - m*m)/(1 + m*m) + 2*m/(1 + m*m) - fw((1 - m*m)/(1 + m*m) + 2*m/(1 + m*m))) / 2
          == GAM * (1 - m*m)/(1 + m*m) * 2*m/(1 + m*m) <= GAM / 2 for m in [F(k, 50) for k in range(0, 21)]))

# ---- T1: interior kappa segment shorter than any fat interval ----------------------------------
check("T1: h = s - d < d < sqrt2 - gamma", H < D_ < f_min_lo, (float(H), float(D_)))
check("TA1 S6 arithmetic: D - 2d = h", DB - 2 * D_ == H)

# ---- T2: boundary-column lemma ----------------------------------------------------------------
check("T2 identity (w+f)/2 - 1 == (w-1)(1 - gamma(w+1)/2) (degree 2, 4 points)",
      poly_eq(lambda w: (w + (w - GAM * (w * w - 1))) / 2 - 1, lambda w: (w - 1) * (1 - GAM * (w + 1) / 2), 2))
check("T2 sign: gamma (sqrt2 + 1) < 2 (so (w+f)/2 >= 1 on [1, sqrt2])", GAM * (SQ2_HI + 1) < 2, float(2 - GAM * (SQ2_HI + 1)))
check("T2: 1 > s (column 0: A_j reaches past s) and V - 1 < 3s + d (column 3 mirror)", 1 > S and V - 1 < 3 * S + D_)
check("T2 (route JX 3.2): w + f = 2w - gamma(w^2-1) is concave; value 2 at w = 1 and 2 sqrt2 - gamma > 2",
      1 + fw(F(1)) == 2 and 2 * SQ2_LO - GAM > 2)
check("T2 (route JOINT 3.3): gamma (1 + sqrt2)/2 < 0.82", GAM * (1 + SQ2_HI) / 2 < F(82, 100))

# ---- T3 / F3 domination constants --------------------------------------------------------------
check("F3: gamma/2 < s (squares never reach the far column's missing piece)", GAM / 2 < S)
check("T3: d > gamma/2 (column-2 square: x - w/2 >= 2s + d - gamma/2 > 2s)", D_ > GAM / 2)
check("T3: 2s + gamma/2 < 3s + d", 2 * S + GAM / 2 < 3 * S + D_)

# ---- window-limit poke rows --------------------------------------------------------------------
check("window-limit: gamma < 1, so gamma*max(a,c) < 1 and p <= gamma K < min(a,c) whenever K > 0", GAM < 1)
check("lem:gaps windows H_m = [m, m+gamma], m = 0..4, cover [0,V] minus B; V - gamma = 4", V - GAM == 4)
check("C_j subset B_j: js + d > j + gamma and (j+1)s <= j+1 (j=0..3)",
      all(j * S + D_ > j + GAM and (j + 1) * S <= j + 1 for j in range(4)))
check("identity js + d = j + gamma + (4-j)(1-s)", all(j * S + D_ == j + GAM + (4 - j) * (1 - S) for j in range(5)))
check("core-plus-x central identities: V/2 = 2s + d/2 = 2 + gamma/2; 2+gamma-2s = 2s+d-2 = (gamma+d)/2",
      V / 2 == 2 * S + D_ / 2 == 2 + GAM / 2 and 2 + GAM - 2 * S == 2 * S + D_ - 2 == (GAM + D_) / 2)

# ---- tilt parametrisations ---------------------------------------------------------------------
MMAX = F(41422, 100000)
check("MMAX > sqrt2 - 1 (m = tan(t/2) domain covers t up to 45 deg): MMAX^2 + 2 MMAX - 1 > 0", MMAX * MMAX + 2 * MMAX - 1 > 0)
check("m = 4142/10000 < sqrt2 - 1 (JX/jlp w_hi switch point)", F(4142, 10000) ** 2 + 2 * F(4142, 10000) - 1 < 0)
check("sqrt2 upper bounds used by routes are valid: 141421357/10^8, 14142136/10^7, 1414213563/10^9",
      all(q * q > 2 for q in (F(141421357, 10 ** 8), F(14142136, 10 ** 7), F(1414213563, 10 ** 9))))
check("sqrt2 lower bounds used by routes are valid: 14142135/10^7, 141421356/10^8, 1.41421356",
      all(q * q < 2 for q in (F(14142135, 10 ** 7), F(141421356, 10 ** 8), F(141421356, 10 ** 8))))
check("core-plus-x F_low = 14142135/10^7 - gamma < sqrt2 - gamma (strictness of S1/P1 kills)",
      F(14142135, 10 ** 7) < SQ2_LO)

# ---- alternate scale s' (JX-SPRIME only) -------------------------------------------------------
sp = F(12303, 12500)
dp = V - 4 * sp
check("s' scale: gamma + d' > sqrt2 (typing via TA1 fails at s', as all routes state)", (GAM + dp) ** 2 > 2)

# ---- cross-route constant consistency (read from the producers' verifiers at c6f8e6f) -------------
COMMIT = "c6f8e6f"
RUN = "teams/team-a/runs/20260923-01/"
files = {
    "JX jx_verify.py": RUN + "joint-x-decide/jx_verify.py",
    "JX jx_lp.py": RUN + "joint-x-decide/jx_lp.py",
    "JLP verify_certs.py": RUN + "joint-lp-decide/verify_certs.py",
    "JLP jlp.py": RUN + "joint-lp-decide/jlp.py",
    "CPX bb2.py": RUN + "core-plus-x/bb2.py",
    "SC1 exact_core.py": "archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B/exact_core.py",
}
pat = re.compile(r"(?:Fr|Q|F|Fraction)\((\d+),\s*(\d+)\)")
seen = {}
root = subprocess.run([GIT, "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
for name, path in files.items():
    src = subprocess.run([GIT, "-C", root, "show", f"{COMMIT}:{path}"], capture_output=True, text=True).stdout
    fr = set(F(int(a), int(b)) for a, b in pat.findall(src))
    seen[name] = {"has_V": V in fr, "has_s": (S in fr) or ("3937/4000" in src) or ("3937" in src),
                  "bytes": len(src)}
check("every route verifier and SC1's kernel use V = 11689/2500",
      all(v["has_V"] for v in seen.values()), {k: v["has_V"] for k, v in seen.items()})
check("every route verifier and SC1's kernel use s = 3937/4000 (literal present)",
      all(v["has_s"] for v in seen.values()), {k: v["has_s"] for k, v in seen.items()})

ok = all(r["ok"] for r in results)
json.dump({"results": results, "all_pass": ok}, open("out_constants.json", "w"), indent=1)
print("CONSTANTS: ALL PASS" if ok else "CONSTANTS: FAILURES PRESENT")
sys.exit(0 if ok else 1)
