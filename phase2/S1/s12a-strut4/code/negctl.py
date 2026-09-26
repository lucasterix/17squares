"""p2-s12a-strut4 negative / positive controls for the leaf decisions of BOTH checkers.

(W) strut-violating witness (data/witness_d03u18.json; delta 3/100, umin -18/100, full angle range):
    exact (arb) verification that it is a genuine configuration of the lemma's relaxed model -- the 7 core squares
    within delta of E1, Q interior-disjoint from all of them, uB.(aQ-a8E1) >= -18/100, centre in the Q-box -- and that
    h < 3/2; then for boxes of radius 0, 1e-9, 1e-6, 1e-4 around it EVERY decision code (1, 2, 3, 10..16) must be
    rejected by check1.verify_box and by check2.decide.
(G) genuine configurations must never be declared infeasible (codes 10..16) nor out of hypothesis (code 1):
    E1 with Q = square 4, E1-family slides of square 4 (u4 = -0.128, -0.1, -0.0568), and the FLOAT near-extremal
    relaxed-model configurations of data/fl_slack_0.03_*_None_2.npy (exactly re-verified as disjoint in arb).
    For E1 itself code 3 must be ACCEPTED (positive control) and codes 1,2,10..16 rejected.
Exit 0 iff all controls behave as required.   Usage: negctl.py
"""
import sys, json, glob
from fractions import Fraction as Fr
import numpy as np
sys.dont_write_bytecode = True
from flint import arb, fmpq
import check1 as C1
import check2 as C2

res = {"W": {}, "G": {}}
ok_all = True


def fq(x):
    x = Fr(x)
    return fmpq(x.numerator, x.denominator)


def exact_config_check(poses, delta, umin):
    """poses: dict int -> (Fr x, Fr y, Fr th). Returns dict of exact checks (check2's vertex-form primitives)."""
    out = {}
    within = True
    for s in (8, 16, 5, 0, 12, 3, 11):
        x, y, th = (C2.iv(v, v) for v in poses[s])
        e = C2.SQ[s]
        dth = th - C2.ANG[s]
        within &= bool(abs(x - e["x"]) < C2.iv(delta, delta) and abs(y - e["y"]) < C2.iv(delta, delta)
                       and abs(dth) < C2.iv(delta, delta))
    out["core_within_delta"] = within
    Q = C2.square(*(C2.iv(v, v) for v in poses[4]))
    disj = True
    for s in (8, 16, 5, 0, 12, 3, 11):
        S = C2.square(*(C2.iv(v, v) for v in poses[s]))
        sep = False
        for m in range(4):
            for (o, q) in ((S, Q), (Q, S)):
                nx, ny = o["N"][m]; ax, ay = o["a"]
                if all(nx * (px - ax) + ny * (py - ay) > C2.arb(1) / 2 for (px, py) in q["V"]):
                    sep = True
        disj &= sep
    out["Q_strictly_disjoint"] = disj
    u = C2.SQ[8]["cos"] * (Q["a"][0] - C2.SQ[8]["x"]) + C2.SQ[8]["sin"] * (Q["a"][1] - C2.SQ[8]["y"])
    out["u_ge_umin"] = bool(u > C2.iv(umin, umin))
    S8 = C2.square(*(C2.iv(v, v) for v in poses[8])); S16 = C2.square(*(C2.iv(v, v) for v in poses[16]))
    P = S16["V"][1]; n8 = S8["N"][3]
    h = n8[0] * (P[0] - S8["a"][0]) + n8[1] * (P[1] - S8["a"][1])
    out["h"] = h.str(12)
    out["h_lt_3/2"] = bool(h < C2.arb(3) / 2)
    out["h_ge_3/2"] = bool(h >= C2.arb(3) / 2)
    return out


def box_from_config(poses, rad):
    """9-dim box (rational intervals) containing the configuration; offsets of 8, 16 from E1 are enclosed using the
    exact E1 intervals of check2's loader (width < 1e-30), enlarged by rad."""
    I = []
    for s in (8, 16):
        e = C2.SQ[s]
        for k, key in enumerate(("x", "y")):
            lo = Fr(poses[s][k]) - Fr(e[key].upper().str(40, radius=False)) - Fr(1, 10**35) - rad
            hi = Fr(poses[s][k]) - Fr(e[key].lower().str(40, radius=False)) + Fr(1, 10**35) + rad
            I.append((lo, hi))
        ang = C2.ANG[s]
        lo = Fr(poses[s][2]) - Fr(ang.upper().str(40, radius=False)) - Fr(1, 10**35) - rad
        hi = Fr(poses[s][2]) - Fr(ang.lower().str(40, radius=False)) + Fr(1, 10**35) + rad
        I.append((lo, hi))
    for k in range(3):
        I.append((Fr(poses[4][k]) - rad, Fr(poses[4][k]) + rad))
    return I


def run_codes(dom1, dom2, I):
    cen = [fq((l + h) / 2) for (l, h) in I]; rd = [fq((h - l) / 2) for (l, h) in I]
    r = {}
    for code in (1, 2, 3, 10, 11, 12, 13, 14, 15, 16):
        r[code] = (bool(dom1.verify_box(cen, rd, code)), bool(dom2.decide(I, code)))
    return r


# ---------------- (W) witness ----------------
Wj = json.load(open("../data/witness_d03u18.json"))
poses = {int(k): tuple(Fr(v) for v in val) for k, val in Wj["poses"].items()}
ex = exact_config_check(poses, Fr(3, 100), Fr(-18, 100))
res["W"]["exact"] = ex
witness_valid = ex["core_within_delta"] and ex["Q_strictly_disjoint"] and ex["u_ge_umin"] and ex["h_lt_3/2"]
# also inside the Q-box and angle range of the domain
xq, yq, tq = poses[4]
witness_valid &= (Fr(5, 2) < xq < Fr(39, 10)) and (Fr(27, 20) < yq < Fr(57, 20)) and (Fr(9, 100) < tq < Fr(333, 200))
res["W"]["witness_valid"] = bool(witness_valid)
ok_all &= bool(witness_valid)
d1 = C1.Checker("D03u18full"); d2 = C2.Dom("D03u18full")
for rad in (Fr(0), Fr(1, 10**9), Fr(1, 10**6), Fr(1, 10**4)):
    I = box_from_config(poses, rad)
    r = run_codes(d1, d2, I)
    accepted = [c for c, v in r.items() if v[0] or v[1]]
    res["W"][f"rad {float(rad):g}: accepted codes"] = accepted
    ok_all &= (len(accepted) == 0)

# ---------------- (G) genuine configurations ----------------
E1f = {s: (Fr(C2.SQ[s]["x"].mid().str(40, radius=False)), Fr(C2.SQ[s]["y"].mid().str(40, radius=False)),
           Fr(C2.ANG[s].mid().str(40, radius=False))) for s in (8, 16, 5, 0, 12, 3, 11)}
E1f[4] = (Fr(C2.SQ[4]["x"].mid().str(40, radius=False)), Fr(C2.SQ[4]["y"].mid().str(40, radius=False)),
          Fr(C2.THB.mid().str(40, radius=False)))
d1 = C1.Checker("D03"); d2 = C2.Dom("D03")
gen = []
# E1 and family slides of square 4 along uB (flush against 8 and 16's corner)
uBx, uBy = C2.SQ[8]["cos"].mid(), C2.SQ[8]["sin"].mid()
for du in (0.0, -0.048, -0.02, 0.023):
    p = dict(E1f)
    x4, y4, t4 = E1f[4]
    p[4] = (x4 + Fr(float(uBx) * du).limit_denominator(10**15), y4 + Fr(float(uBy) * du).limit_denominator(10**15), t4)
    gen.append(("E1 slide %+.3f" % du, p))
# FLOAT near-extremal relaxed-model configurations (chain model, delta 0.03)
sys.path.insert(0, ".")
from fl_model import Model
Mf = Model([8, 16, 5, 0, 12, 3, 6, 11], [4, 13, 9, 2], 0.03)
for fn in sorted(glob.glob("../data/fl_slack_0.03_8-16-5-0-12-3-6-11_4-13-9-2_*.npy")):
    V = np.load(fn)
    for j, v in enumerate(V[:4]):
        X = Mf.X(v)
        p = {s: tuple(Fr(float(c)).limit_denominator(10**12) for c in X[s]) for s in (8, 16, 5, 0, 12, 3, 11, 4)}
        gen.append((fn.split("/")[-1] + f"#{j}", p))
G = []
for name, p in gen:
    ex = exact_config_check(p, Fr(3, 100), Fr(-16, 100))
    rec = {"name": name, "exact": ex}
    if name.startswith("E1"):
        # the family: Q touches 8 and 16 (contact), so 'strictly disjoint' is not expected; feasibility is exact
        pass
    I = box_from_config(p, Fr(1, 10**12))   # the box contains the exact (contact) configuration
    r = run_codes(d1, d2, I)
    bad = [c for c in (1, 10, 11, 12, 13, 14, 15, 16) if r[c][0] or r[c][1]]
    rec["wrongly_accepted"] = bad
    if name == "E1 slide +0.000":
        rec["code3_accepted_by_both"] = r[3][0] and r[3][1]
        rec["code2_accepted"] = [r[2][0], r[2][1]]
        ok_all &= bool(r[3][0] and r[3][1]) and not (r[2][0] or r[2][1])
    if not name.startswith("E1"):
        # FLOAT configurations: only meaningful if exactly verified disjoint; then codes 10..16 must be rejected
        rec["valid"] = ex["core_within_delta"] and ex["Q_strictly_disjoint"]
    ok_all &= (len(bad) == 0)
    G.append(rec)
res["G"] = G
res["exit"] = 0 if ok_all else 1
print(json.dumps(res, indent=1))
sys.exit(res["exit"])
