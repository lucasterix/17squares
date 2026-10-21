"""rd_controls.py -- controls and cross-checks for RD_AREA.txt (worker rd-area).

 C1  independent area routine: area(poly n rect) by exact integration of vertical chords, compared
     EXACTLY with the clipping routine of rd_kernel on random rational squares and sub-cells.
 C2  E1 at L = V (Team B exact rational packing, git show 49d4f23:...; read from a copy made by this
     script with git show): containment, unit rotations, and the budget sum_i I_W(Q_i) <= 16 for the
     uniform weight and for W_T8.28 (a theorem for every packing in [0,V]^2, so it must hold).
 C3  E1 at L = U (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact
     rationals; the rotations are unit only to ~1e-60, so this is information only).
 C4  the 4x4 axis grid of 16 squares in [0,V]^2: every square has I_W = 1 exactly, total 16.
 C5  an actual 16-square packing with all tilts equal to a rational angle phi <= 8.28 deg (a tilted
     4x4 block): containment and disjointness exact, budget <= 16, zone count <= 9.
 C6  the FC1 typed-box witness W1 (12 boxes at 7.5 deg, 8 at 0 deg; a RELAXATION, not a packing):
     its squares overlap, and the zone count / budget show why Theorem ZC does not apply to it.
 C7  float Monte Carlo (information only) of the certified bound I_W >= 9005/10000 on [0, 8.28] deg.
Replay:  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rd_controls.py
"""
import json, math, random, os, subprocess, hashlib
from fractions import Fraction as Fr
from rd_kernel import (V, S, D, H, O, clip, area, weighted_integral, rect, rat_dir, w_hi,
                       weight_from_orbits, to_float_weight, check_weight)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
results = {}

def load_w(fn):
    J = json.load(open(os.path.join(HERE, fn)))
    X = weight_from_orbits(J["m"], {tuple(k): Fr(v) for k, v in zip(J["keys"], J["orbit_values"])})
    check_weight(X)
    return X

XU = [[Fr(1)] * 8 for _ in range(8)]
X828 = load_w("weights/W_T8.28.json")

# ---------------------------------------------------------------- C1: independent area routine
def chord_bounds(poly, x):
    """exact min/max y of the convex polygon on the vertical line at x (None if empty)."""
    ys = []
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if x1 == x2:
            if x == x1:
                ys += [y1, y2]
            continue
        if min(x1, x2) <= x <= max(x1, x2):
            ys.append(y1 + (y2 - y1) * (x - x1) / (x2 - x1))
    if not ys:
        return None
    return min(ys), max(ys)

def area_by_chords(poly, x0, x1, y0, y1):
    xs = [p[0] for p in poly]
    a, b = max(x0, min(xs)), min(x1, max(xs))
    if a >= b:
        return Fr(0)
    cand = set([a, b] + [x for x in xs if a < x < b])
    n = len(poly)
    for i in range(n):
        (px, py), (qx, qy) = poly[i], poly[(i + 1) % n]
        if py != qy:
            for yv in (y0, y1):
                t = (yv - py) / (qy - py)
                if 0 <= t <= 1:
                    xv = px + t * (qx - px)
                    if a < xv < b:
                        cand.add(xv)
    pts = sorted(cand)
    def f(x):
        cb = chord_bounds(poly, x)
        if cb is None:
            return Fr(0)
        return max(Fr(0), min(cb[1], y1) - max(cb[0], y0))
    tot = Fr(0)
    for u, v in zip(pts, pts[1:]):
        tot += (f(u) + f(v)) * (v - u) / 2
    return tot

def weighted_by_chords(poly, X):
    m = len(X)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    tot = Fr(0)
    for i in range(math.floor((min(xs) - D) / S) - 1, math.floor((max(xs) - D) / S) + 2):
        for j in range(math.floor((min(ys) - D) / S) - 1, math.floor((max(ys) - D) / S) + 2):
            bx, by = D + i * S, D + j * S
            for a in range(m):
                for b in range(m):
                    if X[a][b] == 0:
                        continue
                    ar = area_by_chords(poly, bx + a * H / m, bx + (a + 1) * H / m, by + b * H / m, by + (b + 1) * H / m)
                    tot += X[a][b] * ar
    return tot / (H * H)

random.seed(20260923)
ok1 = True
for trial in range(12):
    tdeg = random.uniform(0, 12)
    c, sn, _ = rat_dir(math.tan(math.radians(tdeg)), 1000)
    z = (Fr(random.randint(0, 40000), 10000), Fr(random.randint(0, 40000), 10000))
    a = Fr(random.randint(3000, 5000), 10000)
    K = rect(z, c, sn, a)
    for X in (XU, X828):
        e1 = weighted_integral(K, X)
        e2 = weighted_by_chords(K, X)
        ok1 &= (e1 == e2)
results["C1_independent_area_routine_exact_equal_24_cases"] = ok1
print("C1 independent chord-integration area == clipping area (exact, 24 cases):", ok1)

# ---------------------------------------------------------------- square helpers
def square_poly(x, y, c, sn):
    return rect((x, y), c, sn, Fr(1, 2))

def in_box(poly, L):
    return all(0 <= p[0] <= L and 0 <= p[1] <= L for p in poly)

def sat_disjoint(P, Q):
    """exact separating-axis test for two convex polygons: True if interiors are disjoint."""
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
            nx, ny = y2 - y1, x1 - x2
            pa = [nx * p[0] + ny * p[1] for p in P]
            qa = [nx * p[0] + ny * p[1] for p in Q]
            if max(pa) <= min(qa) or max(qa) <= min(pa):
                return True
    return False

def zone_hit(x, y, T):
    """is the centre in the zone(T) cell of index (k,l) in {1,2,3}^2?"""
    w = w_hi(T); l = w - S * (w * w - 1)
    lo, hi = l / 2 - H, S - l / 2
    def inz(u):
        k = math.floor(u / S); r = u - k * S
        return (lo < r < hi) and k in (1, 2, 3)
    return inz(x) and inz(y)

# ---------------------------------------------------------------- C2: E1 at V (Team B)
blob = subprocess.run([GIT, "-C", ROOT, "show",
                       "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                      capture_output=True, check=True).stdout
E1V = json.loads(blob)
sq = [(Fr(q["x"]), Fr(q["y"]), Fr(q["cos"]), Fr(q["sin"])) for q in E1V["squares"]]
unit = all(c * c + s_ * s_ == 1 for (_, _, c, s_) in sq)
polys = [square_poly(x, y, c, s_) for (x, y, c, s_) in sq]
cont = all(in_box(P, V) for P in polys)
disj = all(sat_disjoint(polys[i], polys[j]) for i in range(17) for j in range(i + 1, 17))
sU = sum(weighted_integral(P, XU) for P in polys)
sW = sum(weighted_integral(P, X828) for P in polys)
ok2 = unit and cont and disj and sU <= 16 and sW <= 16 and len(sq) == 17
results["C2_E1_at_V"] = {"sha256_blob": hashlib.sha256(blob).hexdigest(), "unit_rotations": unit,
                         "containment": cont, "pairwise_disjoint_interiors": disj,
                         "budget_uniform": float(sU), "budget_W828": float(sW), "ok": ok2}
print(f"C2 E1 at V: unit {unit}, contained {cont}, disjoint {disj}, sum I_uniform = {float(sU):.6f}, "
      f"sum I_W828 = {float(sW):.6f} (<= 16): {ok2}")

# ---------------------------------------------------------------- C3: E1 at U (information)
E1U = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
LU = Fr(E1U["L"])
polysU = [square_poly(Fr(q["x"]), Fr(q["y"]), Fr(q["cos"]), Fr(q["sin"])) for q in E1U["squares"]]
sUU = sum(weighted_integral(P, XU) for P in polysU)
sWU = sum(weighted_integral(P, X828) for P in polysU)
results["C3_E1_at_U_information"] = {"L": float(LU), "budget_uniform": float(sUU), "budget_W828": float(sWU)}
print(f"C3 E1 at U (information): L = {float(LU):.12f}, sum I_uniform = {float(sUU):.6f}, sum I_W828 = {float(sWU):.6f}")

# ---------------------------------------------------------------- C4: 4x4 axis grid
g = (V - 4) / 3
grid = [square_poly(Fr(1, 2) + i * (1 + g), Fr(1, 2) + j * (1 + g), Fr(1), Fr(0)) for i in range(4) for j in range(4)]
vals = [weighted_integral(P, X828) for P in grid]
ok4 = all(v >= 1 for v in vals) and sum(vals) <= 16 and all(in_box(P, V) for P in grid)
results["C4_axis_grid"] = {"each_ge_1": all(v >= 1 for v in vals), "sum": str(sum(vals)), "ok": ok4}
print(f"C4 4x4 axis grid: each I_W >= 1: {all(v >= 1 for v in vals)}, sum = {sum(vals)} (must be exactly 16): {ok4 and sum(vals) == 16}")

# ---------------------------------------------------------------- C5: tilted 4x4 block (actual 16-packing)
c, sn, T_ = rat_dir(math.tan(math.radians(8.279)), 10 ** 4)
phi_deg = math.degrees(math.atan2(float(sn), float(c)))
cen = (V / 2, V / 2)
block = []
for i in range(4):
    for j in range(4):
        u, v = Fr(2 * i - 3, 2), Fr(2 * j - 3, 2)
        block.append(square_poly(cen[0] + u * c - v * sn, cen[1] + u * sn + v * c, c, sn))
cont5 = all(in_box(P, V) for P in block)
disj5 = all(sat_disjoint(block[i], block[j]) for i in range(16) for j in range(i + 1, 16))
v5 = [weighted_integral(P, X828) for P in block]
centres = [(sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4) for P in block]
nz = sum(1 for (x, y) in centres if zone_hit(x, y, Fr(828, 100)))
ok5 = cont5 and disj5 and sum(v5) <= 16 and nz <= 9 and phi_deg <= 8.28
results["C5_tilted_block"] = {"phi_deg": phi_deg, "containment": cont5, "disjoint": disj5,
                              "sum": float(sum(v5)), "min": float(min(v5)), "zone_centres": nz, "ok": ok5}
print(f"C5 tilted 4x4 block at phi = {phi_deg:.5f} deg: contained {cont5}, disjoint {disj5}, "
      f"sum I_W = {float(sum(v5)):.5f} <= 16, min I_W = {float(min(v5)):.5f}, centres in zones = {nz} <= 9: {ok5}")

# ---------------------------------------------------------------- C6: FC1 typed-box witness W1
c7, s7, _ = rat_dir(math.tan(math.radians(7.5)), 10 ** 4)
wT = c7 + s7; bT = 1 / wT
xs = [Fr(1, 2), 1 + bT / 2, 1 + 3 * bT / 2, 1 + 5 * bT / 2, Fr(3, 2) + 3 * bT]
W1 = []
for k in (0, 4):
    for r in range(4):
        W1.append(("A", square_poly(xs[k], Fr(1, 2) + r, Fr(1), Fr(0))))
for k in (1, 2, 3):
    for r in range(4):
        W1.append(("T", square_poly(xs[k], wT / 2 + r * bT, c7, s7)))
over = sum(1 for i in range(20) for j in range(i + 1, 20) if not sat_disjoint(W1[i][1], W1[j][1]))
v6 = [(typ, weighted_integral(P, X828)) for typ, P in W1]
cz = [(sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4) for _, P in W1]
nz6 = sum(1 for (x, y) in cz if zone_hit(x, y, Fr(15, 2)))
sub17 = sorted(v for _, v in v6)[:17]
results["C6_FC1_box_witness"] = {"overlapping_pairs": over, "centres_in_zones": nz6,
                                 "min_sum_over_17_of_20": float(sum(sub17)),
                                 "note": "relaxation witness, not a packing"}
print(f"C6 FC1 box witness W1 (relaxation): overlapping square pairs = {over}, centres in 7.5-zones = {nz6}, "
      f"smallest budget sum over any 17 of its 20 squares = {float(sum(sub17)):.4f} (> 16 means no 17 of them "
      f"can be a packing)")

# ---------------------------------------------------------------- C7: float Monte Carlo of the certified bound
Xf = to_float_weight(X828)
random.seed(1)
mn = 9.0
for _ in range(4000):
    t = math.radians(random.uniform(0, 8.28)) * random.choice((1, -1))
    x, y = random.uniform(0, 4), random.uniform(0, 4)
    val = weighted_integral(rect((x, y), math.cos(t), math.sin(t), 0.5), Xf, float(S), float(D), float(H))
    mn = min(mn, val)
results["C7_float_MC_min"] = mn
print(f"C7 float Monte Carlo (4000 samples, information only): min I_W828 = {mn:.5f} (certified >= 0.9005)")

json.dump(results, open(os.path.join(HERE, "rd_controls.json"), "w"), indent=1)
assert ok1 and ok2 and ok4 and ok5 and mn >= 0.9005
print("RD_CONTROLS: ALL PASS")
