"""xa_map.py -- adversary's own replay of TEAM-A-R03-RD-MAP (xaudit-rd-area).  Own code.

Inputs (DATA only, hash-pinned; no producer code imported):
  ../c14-hole-placement/bga_bins.txt  BGA-CURVE bins "a b theta": area(T cap G_per) >= theta for all
      unsigned tilts in [a,b] deg and all centres (Team-A audited SOUND by xaudit-c14-hole-placement;
      NOT master-accepted)
  ../coverage-map/coverage.json       transcribed count rules (m, delta, beta): excluded set
      "tau_1 <= beta and tau_{m+1} <= delta"
BGA (Team-A audited SOUND, not master-accepted): sum over squares of tilt > 1/64 rad of D_i >= 1,
D_i = 1 - area(T_i cap G)/h^2 <= Dbar(t_i), Dbar(x) := sup_{t in [0,x]} (1 - M(t)/h^2) > 0.
Checks:
 (M0) beta_LO = 3052187/409600 deg satisfies w(beta_LO) <= 3/(V-2), so beta_LO <= beta_FC1 (R-D has
      tau_1 > beta_FC1 >= beta_LO);
 (M1) min k per slice: in a slice tau_1 <= hi, k * Dbar(hi) >= 1;
 (M2) each count rule restricted to R-D: m Dbar(min(beta, 8.28)) + (17-m) Dbar(delta_up) < 1 (delta in
      rad converted UP to degrees);
 (M3) ZC-UNIF from the bins: theta_U = min over [0,7.5] of M/h^2 > 8/9 with own zone constants;
 (M4) ZC-UNIF WITHOUT BGA-CURVE: own uniform-weight branch and bound out/U75_*.json (theta 8895/10000).
Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 xa_map.py   (-> xa_map.json)
"""
import json, os, hashlib, math, glob
from fractions import Fraction as Fr
from xa_kernel import V, S, H, PI_LO, w_upper, tan_upper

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

def M(x):
    """certified lower bound of min area(T cap G) over tilts in [0, x]: every t in [0,x] lies in some
    bin [a,b] with a <= t; for each point take the best bin, then the worst point.  Implemented as the
    minimum over the elementary intervals [p_i, p_{i+1}] with p_i < x (or p_i = 0) of the best bin
    containing that elementary interval."""
    pts = sorted(set([p for (a, b, _) in bins for p in (a, b)]))
    assert pts[0] == 0
    vals = []
    for lo, hi in zip(pts, pts[1:]):
        if not (lo < x or lo == 0):
            continue
        cov = [th for (a, b, th) in bins if a <= lo and hi <= b]
        assert cov, (lo, hi)
        vals.append(max(cov))
    assert pts[-1] >= x
    return min(vals)

def Dbar(x):
    return 1 - M(x) / H2

out = {}
# (M0)
beta_lo = Fr(3052187, 409600)
m0 = w_upper(beta_lo) <= 3 / (V - 2)
out["M0_beta_LO_le_beta_FC1"] = m0
print(f"(M0) w(beta_LO = {float(beta_lo):.6f}) <= 3/(V-2): {m0}")
# (M1)
slices = [(beta_lo, Fr(15, 2)), (Fr(15, 2), Fr(31, 4)), (Fr(31, 4), Fr(33, 4)), (Fr(33, 4), Fr(207, 25))]
claimed = [10, 9, 8, 7]
m1 = True; rows = []
for (lo, hi), kc in zip(slices, claimed):
    Db = Dbar(hi)
    kmin = math.ceil(1 / Db)
    m1 &= (kmin == kc)
    rows.append({"tau1_open_lo": float(lo), "tau1_hi": float(hi), "Dbar": float(Db), "k_min": kmin, "claimed": kc})
    print(f"(M1) tau_1 in ({float(lo):.4f}, {float(hi):.4f}]: Dbar = {float(Db):.6f}, k >= {kmin} (claimed {kc})")
out["M1_min_k"] = rows
# (M2)
cov = json.load(open(COV))
m2 = True; n_rules = 0; worst = (Fr(0), None)
for r in cov["count_rules"]:
    if r["id"] == "FC1-uniform":
        continue
    m = r["m"]; beta = Fr(r["beta_deg"])
    dl = Fr(r["delta"]["value"]) if r["delta"]["unit"] == "deg" else Fr(r["delta"]["value"]) * 180 / PI_LO
    top = min(beta, Fr(207, 25))
    if top <= beta_lo:
        continue
    n_rules += 1
    val = m * Dbar(top) + (17 - m) * Dbar(dl)
    m2 &= val < 1
    if val > worst[0]:
        worst = (val, r["id"])
out["M2_rules"] = {"rules_in_RD": n_rules, "all_implied": m2, "worst": [float(worst[0]), worst[1]]}
print(f"(M2) {n_rules} count rules meet R-D; all implied by BGA: {m2}; worst sum {float(worst[0]):.4f} ({worst[1]})")
# (M3)
T = Fr(15, 2)
thU = M(T) / H2
wU = w_upper(T); lT = wU - S * (wU * wU - 1); sig = S + H - lT
g = lambda w: w - S * (w * w - 1) / 2
m3 = thU > Fr(8, 9) and lT > 2 * H and 2 * sig * sig < 1 and g(wU) >= S
out["M3_ZC_UNIF_from_BGA_CURVE"] = {"theta": float(thU), "ok": m3}
print(f"(M3) ZC-UNIF from BGA-CURVE: theta on [0, 7.5] = {float(thU):.6f} > 8/9; zone constants ok: {m3}")
# (M4)
jobs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(HERE, "out", "U75_*.json")))]
if jobs:
    iv = sorted((Fr(J["M1"]), Fr(J["M2"])) for J in jobs)
    m4 = (all(J["status"] == "PASS" and J["worst_exact_ge_theta"] for J in jobs)
          and len(set(J["theta"] for J in jobs)) == 1 and Fr(jobs[0]["theta"]) > Fr(8, 9)
          and iv[0][0] == 0 and all(iv[i][1] == iv[i + 1][0] for i in range(len(iv) - 1))
          and iv[-1][1] >= tan_upper(T) and m3)
    out["M4_ZC_UNIF_own_uniform_certificate"] = {"jobs": len(jobs), "leaves": sum(J["leaves"] for J in jobs),
                                                 "theta": jobs[0]["theta"], "ok": m4}
    print(f"(M4) own uniform-weight certificate on [0, 7.5] deg: {len(jobs)} jobs, "
          f"{sum(J['leaves'] for J in jobs)} leaves, theta {jobs[0]['theta']} > 8/9: {m4}")
else:
    m4 = None
    print("(M4) own uniform-weight certificate not yet run")
ok = m0 and m1 and m2 and m3 and (m4 is not False)
out["ALL_OK"] = ok
json.dump(out, open(os.path.join(HERE, "xa_map.json"), "w"), indent=1)
print("XA_MAP:", "ALL OK" if ok else "FAILURE")
