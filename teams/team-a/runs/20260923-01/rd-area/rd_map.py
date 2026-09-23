"""rd_map.py -- Task 1: what remains of regime R-D after BGA / BGA-CURVE / BGA-COUNT, C13 and FC1.

Exact (Fraction) computation from hash-pinned inputs of other Team-A workers (DATA only, no code
imported):
  ../c14-hole-placement/bga_bins.txt  (BGA-CURVE bins "a b theta": area(T cap G) >= theta for every
                                       unsigned tilt in [a,b] deg and every position; Team-A audited
                                       SOUND by xaudit-c14-hole-placement, not master-accepted)
  ../coverage-map/coverage.json       (transcribed count rules FC1/M1/FF1/RP3/RP4/MP6/MP7/O1)
Checks:
  (1) min k = n(1/64 rad) of an R-D survivor as a function of tau_1, from the BGA budget
      sum over tilted squares of D_i >= 1, D_i = 1 - area(T_i cap G)/h^2 <= Dbar(t_i);
  (2) every count rule (m, delta, beta) of levels L0-L2, restricted to R-D, is IMPLIED by the BGA
      budget, i.e. m*Dbar(beta') + (17-m)*Dbar(delta) < 1 on each R-D slice tau_1 <= beta' <= beta;
  (3) the FC1 companion rows used below are re-derived (b(tau1)+b(tau2)+b(tau3) <= V-2).
Output: rd_map.json and the printed table.  Replay:
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rd_map.py
"""
import json, hashlib, math, os
from fractions import Fraction as Fr
from rd_kernel import V, S, D, H, w_lo, w_hi

HERE = os.path.dirname(os.path.abspath(__file__))
BGA = os.path.join(HERE, "..", "c14-hole-placement", "bga_bins.txt")
COV = os.path.join(HERE, "..", "coverage-map", "coverage.json")
PIN = {BGA: "e5e87f204d2f6bb34041f2a196b57ae03e8557b3015ed41972b215ca66ff6b0e",
       COV: "282a3eecb8d621f2d15ff279f9237adee861186dd90d007fda84d336e4ad9b09"}
for fn, hx in PIN.items():
    assert hashlib.sha256(open(fn, "rb").read()).hexdigest() == hx, fn

H2 = H * H
bins = []
for line in open(BGA):
    line = line.split("#")[0].strip()
    if line:
        a, b, th = line.split()
        bins.append((Fr(a), Fr(b), Fr(th)))
# elementary intervals of [0, 109/4]
pts = sorted(set([p for (a, b, _) in bins for p in (a, b)]))
assert pts[0] == 0
elem = []
for lo, hi in zip(pts, pts[1:]):
    cover = [th for (a, b, th) in bins if a <= lo and hi <= b]
    assert cover, (lo, hi)
    elem.append((lo, hi, max(cover)))   # every t in [lo,hi] has area >= max theta of covering bins
# Dbar(x) = sup over t in [0, x] of the certified deficit bound 1 - M(t)/h^2
def Dbar(x):
    x = Fr(x)
    # t in [0, x] lies in an elementary interval [lo, hi] with lo < x, or t = 0 (first interval)
    vals = [1 - th / H2 for (lo, hi, th) in elem if lo < x or lo == 0]
    return max(vals)

BETA_FC1_HI = Fr(12208749, 1638400)   # coverage.json aux: 2+3/w(beta) < V here, so beta_FC1 < this
BETA_FC1_LO = Fr(3052187, 409600)
RD_TOP = Fr(828, 100)

out = {"inputs": {os.path.relpath(k, HERE): v for k, v in PIN.items()}}

# (1) min k per tau_1 slice: slices between consecutive elementary endpoints inside (beta_FC1, 8.28]
cuts = sorted(set([p for p in pts if BETA_FC1_LO < p < RD_TOP] + [BETA_FC1_LO, RD_TOP]))
table = []
for lo, hi in zip(cuts, cuts[1:]):
    dmax = Dbar(hi)
    kmin = math.ceil(1 / dmax) if dmax > 0 else None
    table.append({"tau1_open_lo": str(lo), "tau1_hi": str(hi), "Dbar": str(dmax),
                  "Dbar_float": float(dmax), "k_min": kmin})
# merge consecutive slices with equal k_min
merged = []
for r in table:
    if merged and merged[-1]["k_min"] == r["k_min"]:
        merged[-1]["tau1_hi"] = r["tau1_hi"]
    else:
        merged.append(dict(r))
out["min_k_BGA"] = merged
print("(1) R-D minimum k from BGA + BGA-CURVE (k >= ceil(1/Dbar(tau_1-slice top))):")
for r in merged:
    print(f"   tau_1 in ({float(Fr(r['tau1_open_lo'])):.4f}, {float(Fr(r['tau1_hi'])):.4f}]  =>  k >= {r['k_min']}")

# (2) implication of the count rules inside R-D
cov = json.load(open(COV))
def delta_deg(dl):
    if dl["unit"] == "deg":
        return Fr(dl["value"])
    # radians -> degrees, upper bound (a larger delta only weakens the implication check)
    from rd_kernel import PI_LO
    return Fr(dl["value"]) * 180 / PI_LO
impl = []
allimpl = True
for r in cov["count_rules"]:
    m = r["m"]; beta = Fr(r["beta_deg"]); dl = delta_deg(r["delta"])
    if r["id"] in ("FC1-uniform",):
        continue
    top = min(beta, RD_TOP)
    if top <= BETA_FC1_LO:
        impl.append({"id": r["id"], "in_RD": False}); continue
    # worst case: m squares at Dbar(top), 17-m squares at Dbar(delta)
    val = m * Dbar(top) + (17 - m) * Dbar(dl)
    ok = val < 1
    allimpl &= ok
    impl.append({"id": r["id"], "level": r["level"], "m": m, "delta_deg_upper": float(dl),
                 "beta": str(beta), "worst_sum_D": str(val), "worst_sum_D_float": float(val),
                 "implied_by_BGA_inside_RD": ok})
out["count_rules_implied"] = impl
print("(2) count rules restricted to R-D implied by the BGA budget:", allimpl)
for r in impl:
    if r.get("in_RD", True):
        print(f"   {r['id']:8s} {r['level']}  worst sum D = {r['worst_sum_D_float']:.4f}  implied={r['implied_by_BGA_inside_RD']}")

# (3) FC1 companion at tau_1 <= 8.28: b(tau2)+b(tau3) <= V-2-b(8.28)
bT = 1 / w_hi(Fr(828, 100))
def b_lo(deg):  # lower bound of 1/w
    return 1 / w_hi(deg)
def b_hi(deg):
    return 1 / w_lo(deg)
# tau2 > 7.049: if tau2 <= 7.049 then b(tau2), b(tau3) >= b(7.049) and b(8.28)+2b(7.049) > V-2
c2 = bT + 2 * b_lo(Fr(7049, 1000)) > V - 2
# tau3 > 5.890: if tau3 <= 5.89 then b(tau1)+b(tau2) >= 2 b(8.28), b(tau3) >= b(5.89)
c3 = 2 * bT + b_lo(Fr(589, 100)) > V - 2
out["FC1_companion_828"] = {"tau2_gt_7.049": c2, "tau3_gt_5.890": c3}
print("(3) FC1 companion at tau_1 <= 8.28: tau_2 > 7.049:", c2, " tau_3 > 5.890:", c3)
# (4) Corollary ZC-UNIF: Theorem ZC with the UNIFORM weight and the audited BGA-CURVE bins.
#     theta_unif(T) = min over t in [0,T] of M(t)/h^2 (certified by BGA-CURVE); zone constants at T.
def theta_unif(T):
    return min(th / H2 for (lo, hi, th) in elem if lo < T or lo == 0)
T_U = Fr(15, 2)
th_u = theta_unif(T_U)
wT = w_hi(T_U); lT = wT - S * (wT * wT - 1); sig = S + H - lT
gT = wT - S * (wT * wT - 1) / 2
c4 = th_u > Fr(8, 9) and 2 * sig * sig < 1 and gT >= S and lT / 2 - H > 0
nxt = min(th / H2 for (lo, hi, th) in elem if lo < Fr(31, 4) or lo == 0)
out["ZC_uniform_BGA_curve"] = {"T": "15/2", "theta": str(th_u), "theta_float": float(th_u),
                               "zone_cell_side": float(sig), "g_at_wT": float(gT), "ok": c4,
                               "theta_on_[0,7.75]_float": float(nxt)}
print(f"(4) ZC with the uniform weight and BGA-CURVE: theta on [0, 7.5] = {float(th_u):.6f} > 8/9: {c4}"
      f"  (on [0, 7.75] only {float(nxt):.6f} < 8/9)")
assert allimpl and c2 and c3 and c4
json.dump(out, open(os.path.join(HERE, "rd_map.json"), "w"), indent=1)
print("RD_MAP: ALL CHECKS PASS")
