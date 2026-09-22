"""
Independent replay of the four typed-cell certificates + negative controls +
exact witnesses.  Uses ONLY my_kernel.py (written for this audit).
The producers' JSON files are read as DATA (numbers to be checked), never
imported as code.
"""
import json, sys
from fractions import Fraction as F
sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/r2_20260922/audit-typed-cell")
from my_kernel import *

TARGET = F(11689, 2500)
ROOT = "/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/"
prod = json.load(open(ROOT + "master22-coupled-lp/certificate.json"))
mast = json.load(open(ROOT + "master-parallel-20260922/typed_cell_replay.json"))
assert F(prod["target_L"]) == TARGET

print("pi enclosure (Hutton, mine): [%s, %s]  width %s (eye)" % (eye(PI_LO, 30), eye(PI_HI, 30), eye(PI_HI - PI_LO, 40)))
print()
results = {}
for pc, mc in zip(prod["certificates"], mast["certificates"]):
    name = pc["name"]; assert mc["name"] == name
    delta, a, b = F(pc["delta"]), F(pc["a"]), F(pc["b"])
    print("=" * 78)
    print("CERTIFICATE %s   delta=%s  a=%s  b=%s  (degrees)" % (name, delta, a, b))
    # ---- my own quantities, endpoint mode (with derivative sign check) ------
    R = certify(delta, a, b, TARGET, beta_mode="endpoint")
    Q = R["Q"]
    print("  hypotheses:", Q["hyp"])
    for k in ("alpha", "beta", "q", "rho", "eps"):
        print("  %-5s >= %s (eye)" % (k, eye(Q[k])))
    # subdivision-mode beta must be <= endpoint beta (endpoint is the exact min)
    Rs = certify(delta, a, b, TARGET, beta_mode="subdiv", K=64)
    print("  beta(subdiv,K=64) >= %s (eye)  [must be <= beta(endpoint)+tiny]: %s"
          % (eye(Rs["Q"]["beta"]), Rs["Q"]["beta"] <= Q["beta"]))
    # ---- producer's C1,C2 ---------------------------------------------------
    C1p, C2p = F(pc["C1"]), F(pc["C2"])
    Rp = certify(delta, a, b, TARGET, C1=C1p, C2=C2p, beta_mode="endpoint")
    print("  producer  C1=%s C2=%s  bound=%s (%s)  ineq:%s  >=target:%s"
          % (C1p, C2p, Rp["bound"], eye(Rp["bound"], 6), Rp["ok_ineq"], Rp["bound"] >= TARGET))
    assert Rp["bound"] == F(pc["proved_bound"]), "producer's printed bound != 1+2C1+2C2"
    # ---- master's improved C1,C2 -------------------------------------------
    C1m, C2m = F(mc["improved_C1"]), F(mc["improved_C2"])
    Rm = certify(delta, a, b, TARGET, C1=C1m, C2=C2m, beta_mode="endpoint")
    print("  master    C1=%s C2=%s  bound=%s (%s)  ineq:%s  >=target:%s"
          % (C1m, C2m, Rm["bound"], eye(Rm["bound"], 6), Rm["ok_ineq"], Rm["bound"] >= TARGET))
    assert Rm["bound"] == F(mc["improved_bound"]), "master's printed bound != 1+2C1+2C2"
    # ---- my own maximal (floor 1e-6) -----------------------------------------
    print("  mine      C1=%s C2=%s  bound=%s (%s)  ok:%s"
          % (R["C1"], R["C2"], R["bound"], eye(R["bound"], 6), R["ok"]))
    print("  mine == master improved: C1 %s, C2 %s" % (R["C1"] == C1m, R["C2"] == C2m))
    # master's 1e-9 rational lower bounds must be <= my lower bounds + they must be <= truth:
    # I can only check they do not exceed MY upper bounds.  Compute my upper bounds too.
    wd = w_enclosure(delta); wb = w_enclosure(b); wa = w_enclosure(a)
    ub = dict(alpha=1 / wd[0], beta=(1 + w_enclosure(b - delta)[1]) / (2 * wb[0]),
              q=1 / wb[0], rho=(1 + w_enclosure(2 * a)[1]) / (2 * wb[0]), eps=(wa[1] - 1) / 2)
    names = dict(alpha="alpha", beta="beta", gamma="q", opposite="rho", epsilon="eps")
    for k, v in mc["rational_lower_bounds"].items():
        v = F(v); kk = names[k]
        # a valid lower bound must be <= true value <= my upper bound; and since master rounds
        # down to 1e-9 it should also be within 1e-9 below my lower bound
        assert v <= ub[kk], "master's %s lower bound exceeds my upper enclosure" % k
        assert v <= Q[kk] + F(1, 10**9), "master's %s lower bound is above mine by > 1e-9" % k
    print("  master's nine-digit lower bounds: all <= my upper enclosures and within 1e-9 of my lower bounds: OK")
    results[name] = dict(ok=R["ok"] and Rp["ok"] and Rm["ok"], my_bound=str(R["bound"]),
                         my_C1=str(R["C1"]), my_C2=str(R["C2"]),
                         producer_ok=Rp["ok"], master_ok=Rm["ok"])

print()
print("=" * 78)
print("ALL FOUR: ", {k: v["ok"] for k, v in results.items()})
assert all(v["ok"] for v in results.values())

# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("NEGATIVE CONTROLS (each must FAIL, i.e. bound < target)")
def ctrl(label, delta, a, b, **kw):
    R = certify(delta, a, b, TARGET, **kw)
    print("  %-58s bound=%s  ok=%s" % (label, eye(R["bound"], 6), R["ok"]))
    return R
n1 = ctrl("N1: A's box, wall inset switched OFF (eps:=0)", F(1, 2), 6, 7, use_eps=False)
n2 = ctrl("N2: single tilt 7.3 deg, delta=1/2  (just past the frontier)", F(1, 2), F(73, 10), F(73, 10))
n3 = ctrl("N3: band [5,7] (a below delta*), delta=1", 1, 5, 7)
n4 = ctrl("N4: two-band spread [5.35,7.5], delta=1/4", F(1, 4), F(107, 20), F(15, 2))
n5 = ctrl("N5: A's box with the producer's C2 raised to 0.9460", F(1, 2), 6, 7, C1=F(9450, 10000), C2=F(9460, 10000))
assert not any(r["ok"] for r in (n1, n2, n3, n4, n5)), "A NEGATIVE CONTROL PASSED"
print("  all five controls FAIL as required")

# N6: derivative-sign condition matters.  Choose a box where it FAILS and show
# the endpoint formula would OVERSTATE beta relative to the subdivision bound.
print()
print("N6: derivative-sign control (delta=18, a=20, b=22.5 deg; b+delta=40.5<=45, 2b=45<=45)")
Q6 = quantities(18, 20, F(45, 2), beta_mode="subdiv", K=256)
print("  sign condition 2sin(delta)<cos(b)-sin(b):", Q6["hyp"]["2sin(delta)<cos(b)-sin(b)"])
wb = w_enclosure(F(45, 2)); endpoint_beta_upper = (1 + w_enclosure(F(45, 2) - 18)[1]) / (2 * wb[0])
print("  endpoint formula f(b) <= %s (eye);  rigorous subdivision lower bound = %s (eye)"
      % (eye(endpoint_beta_upper), eye(Q6["beta"])))
print("  endpoint formula would OVERSTATE the minimum:", endpoint_beta_upper > Q6["beta"])
try:
    quantities(18, 20, F(45, 2), beta_mode="endpoint"); print("  ERROR: endpoint mode did not refuse")
except AssertionError as e:
    print("  endpoint mode correctly refuses:", e)

# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("EXACT WITNESS: closed cells of width exactly q FAIL (touching pair), rational tilt")
# cos t = 40/41, sin t = 9/41  (t ~ 12.68 deg).  w = 49/41, q = 1/w = 41/49.
c, s = F(40, 41), F(9, 41); assert c * c + s * s == 1
w = c + s; q = 1 / w
dz = (q, q)     # opposite corners of a closed cell of width q
gap = c * dz[0] + s * dz[1] - 1     # projection onto the edge normal minus half-width sum
print("  tilt with cos=40/41 sin=9/41: w=%s q=%s ; centre difference (q,q); SAT gap on normal (cos,sin) = %s"
      % (w, q, gap))
assert gap == 0
print("  gap == 0 exactly: the two squares TOUCH (admissible) at ||dz||_inf = q  =>  closed cells of")
print("  width exactly q give no contradiction; the theorem needs eta<1 (strict) or half-open cells.")
# the other three normals: are any strictly separating?  (they are not; touching only)
others = [(-s) * dz[0] + c * dz[1] - 1, -(c * dz[0] + s * dz[1]) - 1, -((-s) * dz[0] + c * dz[1]) - 1]
print("  other normals' gaps:", others, " (all < 0: not separating; the pair is separated ONLY by touching)")

# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("EXACT WITNESS: boundary column gains eps ONCE (not 2 eps)")
# take certificate A at L slightly below the bound; T squares at tilt exactly a=6 deg.
# centre x-range for a T square: [1/2+eps, L-1/2-eps]; boundary column [1/2, 1/2+eta*C1).
# Two T centres at x=1/2+eps and x'=1/2+eta*C1 - h (h>0 tiny): dx = eta*C1 - eps - h.
Q = quantities(F(1, 2), 6, 7)
C1, C2 = F(945237, 10**6), F(897331, 10**6)
L = F(46756, 10**4); eta = (L - 1) / (2 * C1 + 2 * C2)
print("  eta = %s (eye) < 1: %s" % (eye(eta), eta < 1))
dx_sup = eta * C1 - Q["eps"]
print("  sup |dx| over TT pairs in the first column = eta*C1 - eps = %s (eye) ; C1 - eps = %s ; q >= %s"
      % (eye(dx_sup), eye(C1 - Q["eps"]), eye(Q["q"])))
assert dx_sup < C1 - Q["eps"] <= Q["q"]
print("  eta*C1-eps < C1-eps <= q : OK  (only ONE eps is available; both squares sit on the same side)")

json.dump(results, open("/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/r2_20260922/audit-typed-cell/replay_results.json", "w"), indent=1)
print()
print("REPLAY DONE: four certificates PASS with my kernel; five negative controls FAIL; N6 shows sign condition is load-bearing.")
