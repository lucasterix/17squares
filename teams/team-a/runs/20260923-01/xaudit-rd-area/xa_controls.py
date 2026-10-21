"""xa_controls.py -- adversary's own controls for the rd-area claims (xaudit-rd-area).
Own code; imports only xa_kernel and the standard library.

 K1  E1 at L = V (Team B exact rational packing, read with `git show 49d4f23:...`): exact unit
     rotations, containment, pairwise disjoint interiors (own separating-axis test); unsigned tilts;
     theta_max > 9 deg (so E1 is outside RD-EMPTY and RD-EXT); Theorem WB holds for the uniform weight,
     W_T8.28 and W10_T9.0 (sum <= 16, exact); Lemma Z consistency on every E1 square with w <= w*
     whose centre coordinate is outside its own zone (I_W >= 1, exact).
 K2  E1 at L = U (archive/legacy_workspace/candidate_data.json, 60-digit decimals as rationals;
     rotations unit only to ~1e-60; INFORMATION ONLY): tilts and budgets.
 K3  the producer's witness C5 re-built independently: 16 squares at the rational rotation
     (5816099, 846300)/5877349 in a 4x4 block centred at (V/2, V/2); exact containment/disjointness;
     every square has I_W = 1 exactly for W_T8.28 and W10_T9.0; centres vs zones.
 K4  the 4x4 axis grid: I_W = 1 per square exactly, total 16 (equality case of WB).
Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 xa_controls.py   (-> xa_controls.json)
"""
import json, os, subprocess, hashlib, math
from fractions import Fraction as Fr
from xa_kernel import S, D, H, O, V, Weight, green_integral, load_weight_json, w_upper

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
out = {}

def square(z, c, sn):
    x0, y0 = z
    return [(x0 + (x * c - y * sn) / 2, y0 + (x * sn + y * c) / 2) for (x, y) in ((1, -1), (1, 1), (-1, 1), (-1, -1))]

def contained(P, L):
    return all(0 <= x <= L and 0 <= y <= L for (x, y) in P)

def disjoint_interiors(P, Q):
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
            nx, ny = y2 - y1, x1 - x2
            a = [nx * x + ny * y for (x, y) in P]
            b = [nx * x + ny * y for (x, y) in Q]
            if max(a) <= min(b) or max(b) <= min(a):
                return True
    return False

def unsigned_tilt_deg(c, sn):
    t = math.degrees(math.atan2(float(sn), float(c))) % 90.0
    return min(t, 90.0 - t)

def reduce90(c, sn):
    """(c', sn') = rotation of (c, sn) by a multiple of 90 deg with c' > 0, |sn'| <= c' (same square)."""
    for _ in range(4):
        if c > 0 and abs(sn) <= c:
            return c, sn
        c, sn = sn, -c
    raise AssertionError

XU = [[Fr(1)]]
WU = Weight(XU)
W8 = Weight(load_weight_json(json.load(open(os.path.join(HERE, "../rd-area/weights/W_T8.28.json")))))
W9 = Weight(load_weight_json(json.load(open(os.path.join(HERE, "../rd-area/weights/W10_T9.0.json")))))
WEIGHTS = {"uniform": WU, "W_T8.28": W8, "W10_T9.0": W9}

def own_zone_outside(u, l):
    r = u - math.floor(u / S) * S
    return not (l / 2 - H < r < S - l / 2)

# ---------------------------------------------------------------- K1
blob = subprocess.run([GIT, "-C", ROOT, "show",
                       "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                      capture_output=True, check=True).stdout
E = json.loads(blob)
LV = Fr(E["L"])
sq = [(Fr(q["x"]), Fr(q["y"]), Fr(q["cos"]), Fr(q["sin"])) for q in E["squares"]]
unit = all(c * c + s_ * s_ == 1 for (_, _, c, s_) in sq)
polys = [square((x, y), c, s_) for (x, y, c, s_) in sq]
cont = all(contained(P, LV) for P in polys) and LV == V
disj = all(disjoint_interiors(polys[i], polys[j]) for i in range(len(polys)) for j in range(i + 1, len(polys)))
tilts = [unsigned_tilt_deg(c, s_) for (_, _, c, s_) in sq]
budgets = {k: sum(green_integral(P, W) for P in polys) for k, W in WEIGHTS.items()}
# Lemma Z consistency on E1 squares with w <= w* (w exact from the reduced rational rotation)
lz_checked = 0; lz_ok = True; low_tilt = []
for (x, y, c, s_), P in zip(sq, polys):
    c2, s2 = reduce90(c, s_)
    w = c2 + abs(s2)
    if S * w * w - 2 * w + S <= 0:            # g(w) >= s  <=> w in [w_-, w*]; w >= 1 always
        l = w - S * (w * w - 1)
        if l >= 2 * H and (own_zone_outside(x, l) or own_zone_outside(y, l)):
            for k, W in WEIGHTS.items():
                lz_checked += 1
                lz_ok &= green_integral(P, W) >= 1
        low_tilt.append(round(unsigned_tilt_deg(c, s_), 4))
k1 = (unit and cont and disj and len(sq) == 17 and max(tilts) > 9 and all(v <= 16 for v in budgets.values()) and lz_ok)
out["K1_E1_at_V"] = {"blob_sha256": hashlib.sha256(blob).hexdigest(), "L": str(LV), "n": len(sq),
                     "unit_rotations": unit, "contained": cont, "disjoint": disj,
                     "theta_max_deg": max(tilts), "tilts_deg_sorted": sorted(round(t, 4) for t in tilts),
                     "budgets": {k: float(v) for k, v in budgets.items()},
                     "lemmaZ_consistency_checks": lz_checked, "lemmaZ_ok": lz_ok,
                     "squares_with_w_le_wstar_tilts": low_tilt, "ok": k1}
print(f"K1 E1 at V: unit {unit}, contained {cont}, disjoint {disj}, theta_max = {max(tilts):.4f} deg > 9; "
      f"budgets " + ", ".join(f"{k} {float(v):.6f}" for k, v in budgets.items()) + " (all <= 16);"
      f" Lemma Z consistency {lz_checked} checks ok {lz_ok} => {k1}")
print(f"   E1 tilts (deg, sorted): {sorted(round(t, 2) for t in tilts)}")

# ---------------------------------------------------------------- K2 (information)
EU = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
sqU = [(Fr(q["x"]), Fr(q["y"]), Fr(q["cos"]), Fr(q["sin"])) for q in EU["squares"]]
polU = [square((x, y), c, s_) for (x, y, c, s_) in sqU]
tU = [unsigned_tilt_deg(c, s_) for (_, _, c, s_) in sqU]
bU = {k: float(sum(green_integral(P, W) for P in polU)) for k, W in WEIGHTS.items()}
out["K2_E1_at_U_information"] = {"L_float": float(Fr(EU["L"])), "theta_max_deg": max(tU), "budgets": bU}
print(f"K2 E1 at U (information): L = {float(Fr(EU['L'])):.12f}, theta_max = {max(tU):.4f} deg, budgets {bU}")

# ---------------------------------------------------------------- K3 tilted 4x4 block
c, sn = Fr(5816099, 5877349), Fr(846300, 5877349)
assert c * c + sn * sn == 1
phi = unsigned_tilt_deg(c, sn)
cen = (V / 2, V / 2)
cent = []
for i in range(4):
    for j in range(4):
        u, v = Fr(2 * i - 3, 2), Fr(2 * j - 3, 2)
        cent.append((cen[0] + u * c - v * sn, cen[1] + u * sn + v * c))
blk = [square(z, c, sn) for z in cent]
cont3 = all(contained(P, V) for P in blk)
disj3 = all(disjoint_interiors(blk[i], blk[j]) for i in range(16) for j in range(i + 1, 16))
vals = {k: [green_integral(P, W) for P in blk] for k, W in WEIGHTS.items()}
w = c + sn; l = w - S * (w * w - 1)
in_zone = sum(1 for (x, y) in cent if not own_zone_outside(x, l) and not own_zone_outside(y, l))
k3 = cont3 and disj3 and phi <= 8.28 and all(all(v == 1 for v in vals[k]) for k in ("W_T8.28", "W10_T9.0"))
out["K3_tilted_block"] = {"phi_deg": phi, "contained": cont3, "disjoint": disj3,
                          "values_all_exactly_1": {k: all(v == 1 for v in vals[k]) for k in vals},
                          "sums": {k: str(sum(vals[k])) for k in vals}, "centres_in_own_zone": in_zone,
                          "ok": k3}
print(f"K3 tilted 16-block at phi = {phi:.5f} deg: contained {cont3}, disjoint {disj3}; I_W == 1 exactly for "
      + ", ".join(f"{k}: {all(v == 1 for v in vals[k])}" for k in vals) + f"; centres in own zone: {in_zone} => {k3}")

# ---------------------------------------------------------------- K4 axis grid
g = (V - 4) / 3
grid = [square((Fr(1, 2) + i * (1 + g), Fr(1, 2) + j * (1 + g)), Fr(1), Fr(0)) for i in range(4) for j in range(4)]
k4 = all(contained(P, V) for P in grid) and all(
    all(green_integral(P, W) == 1 for P in grid) for W in WEIGHTS.values())
out["K4_axis_grid_each_exactly_1"] = k4
print(f"K4 4x4 axis grid: every square I_W == 1 exactly for all three weights: {k4}")
ok = k1 and k3 and k4
out["ALL_OK"] = ok
json.dump(out, open(os.path.join(HERE, "xa_controls.json"), "w"), indent=1)
print("XA_CONTROLS:", "ALL OK" if ok else "FAILURE")
