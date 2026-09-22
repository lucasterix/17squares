"""Emit the replayable certificate as JSON, and run the consistency checks that
must hold against everything already established on this project."""
import json, math
from fractions import Fraction as F
import check_gapband as G

TARGET = F(46756, 10000)
BOXES = [("A", F(1, 2), F(6), F(7)),
         ("B", F(1), F(535, 100), F(7)),
         ("C", F(1, 2), F(6), F(72, 10)),
         ("D", F(2), F(535, 100), F(13, 2))]

out = {"target_L": str(TARGET), "mechanism": "gap-band cell theorem "
       "(type-dependent pair separations + tilted-square wall inset + "
       "non-uniform 4x4 grid, boundary columns wider than interior)",
       "certificates": []}
for name, delta, a, b in BOXES:
    ok, d = G.certify(delta, a, b, TARGET, verbose=False)
    C1 = G.floor_frac(min(d['alpha'], d['beta'], d['gamma']+d['eps'], d['pmp']+d['eps']))
    C2 = G.floor_frac(min(d['alpha'], d['beta'], d['gamma'], d['pmp']))
    out["certificates"].append(dict(
        name=name, verdict=bool(ok),
        domain="every tilt in [-%s,%s] u +-[%s,%s] degrees (mod 90)" % (delta, delta, a, b),
        delta=str(delta), a=str(a), b=str(b),
        alpha_lower=str(d['alpha']), beta_lower=str(d['beta']),
        gamma_lower=str(d['gamma']), pmp_lower=str(d['pmp']), eps_lower=str(d['eps']),
        C1=str(C1), C2=str(C2), proved_bound=str(1 + 2*C1 + 2*C2),
        proved_bound_float=float(1 + 2*C1 + 2*C2)))
    print("%s: %s  L >= %.6f   domain %s" % (name, "PASS" if ok else "FAIL",
          float(1+2*C1+2*C2), out["certificates"][-1]["domain"]))

# ---------------- consistency checks against established results -------------
print("\nCONSISTENCY CHECKS (each must pass or the theorem is refuted):")
checks = []
# 1. The known optimum must NOT lie in any certified domain, else we would have
#    contradicted the exact construction s_17 <= U < 4.6756.
opt = [50.19504, 0.0, 0.0, 50.19504, 50.19504, 50.19504, 0.0, 36.62379,
       50.19504, 0.0, 0.0, 0.0, 0.0, 50.19504, 0.0, 0.0, 0.0]
def rep(t):                      # representative in [-45,45] mod 90
    t = math.fmod(t, 90.0)
    if t > 45: t -= 90
    if t < -45: t += 90
    return t
for c in out["certificates"]:
    delta, a, b = float(F(c["delta"])), float(F(c["a"])), float(F(c["b"]))
    inD = all(abs(rep(t)) <= delta or a <= abs(rep(t)) <= b for t in opt)
    checks.append(("optimum NOT in domain %s" % c["name"], not inD))
# 2. The classical 4+1/sqrt2 packing (16 axis-parallel + one at 45 deg) must not
#    lie in a certified domain either.
classical = [0.0]*16 + [45.0]
for c in out["certificates"]:
    delta, a, b = float(F(c["delta"])), float(F(c["a"])), float(F(c["b"]))
    inD = all(abs(rep(t)) <= delta or a <= abs(rep(t)) <= b for t in classical)
    checks.append(("classical 4+1/sqrt2 packing NOT in domain %s" % c["name"], not inD))
# 3. Our bound must never exceed 5, the true value for all-axis-parallel.
for c in out["certificates"]:
    checks.append(("bound %s <= 5 (all-axis-parallel truth)" % c["name"],
                   c["proved_bound_float"] <= 5.0))
# 4. Our bound must dominate the tilt lemma L2 on the same domain: 1+4/w(b).
for c in out["certificates"]:
    b = float(F(c["b"])); L2 = 1 + 4/(math.cos(math.radians(b))+math.sin(math.radians(b)))
    checks.append(("bound %s (%.5f) >= tilt lemma L2 (%.5f)" % (c["name"],
                   c["proved_bound_float"], L2), c["proved_bound_float"] >= L2 - 1e-12))
allok = True
for nm, v in checks:
    print("   [%s] %s" % ("PASS" if v else "FAIL", nm)); allok &= v
out["consistency_checks"] = [{"check": nm, "pass": bool(v)} for nm, v in checks]
out["all_consistency_passed"] = bool(allok)
with open("certificate.json", "w") as f:
    json.dump(out, f, indent=1)
print("\nwrote certificate.json ; all consistency checks passed:", allok)
assert allok, "A CONSISTENCY CHECK FAILED -- the theorem would be refuted"

# ---- EXACT OBSTRUCTION to wall-only (fully branch-shared) certificates ------
# Section B suggests sharing work by using certificates supported only on wall
# atoms and already-fixed branches, since those are valid for every completion.
# The purest form of that -- support on wall atoms ALONE -- is provably worthless.
print("\nOBSTRUCTION LEMMA (exact): wall-only certificates cap at max_i w(theta_i).")
print("Witness: put every centre at (L/2, L/2).  Then for L = max_i w(theta_i)")
print("every wall atom is satisfied, so the wall-only system is FEASIBLE there,")
print("so no nonnegative combination of wall atoms can prove any larger bound.")
import itertools
def w_f(t): return abs(math.cos(t))+abs(math.sin(t))
ths = [math.radians(x) for x in [0.5,-0.5,6,7,-6,-7,0,6.5,-6.5,1,2,3,4,5,5.35,6.2,-3.1]]
Lw = max(w_f(t) for t in ths)
worst = min(min(Lw/2 - w_f(t)/2, Lw - Lw/2 - w_f(t)/2) for t in ths)
print("   %d sample tilts"%len(ths)+", L = max w = %.9f ; min wall-atom slack = %.3e (>=0 required)"
      % (Lw, worst))
assert worst >= -1e-15, "wall-only witness is infeasible -- lemma wrong"
print("   => wall-only bound <= %.6f, versus the target 4.6756. Sharing on wall"
      % Lw)
print("      atoms alone gains nothing; a useful certificate must commit to pair")
print("      branches, and the cell theorem above does so for all 136 pairs at")
print("      once by using only the WEAKEST COMMON consequence of each pair's 8")
print("      branches -- never enumerating them.")
