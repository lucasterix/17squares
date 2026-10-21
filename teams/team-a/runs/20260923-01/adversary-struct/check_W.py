"""Audit items 1-3 and 9 (W parts): constants, W1, W2, W3, W5.

Exact (Fraction) checks of every numeric claim made in STRUCT.md sections 0-1,
plus counterexample attempts for W2 and W3 with exactly rational rotations.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-struct/check_W.py
Output: check_W.json next to this file; prints one summary line per block.
Random sampling here is DISCOVERY for counterexample attempts; every
accept/reject decision is exact.  No sample is used as a proof.
"""
import json, os, random, sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kernel import (V, GAMMA, S_OFF, S_ALT, Scale, verts, interiors_disjoint,
                    inside_box, full_row_range, G, full_row_vertical, Y4, norm, length)

out = {}

# ------------------------------------------------------------------ constants
sc, alt = Scale(S_OFF), Scale(S_ALT)
c = {}
c["d"] = sc.d == F(3693, 5000)
c["gamma"] = GAMMA == F(1689, 2500)
c["iota"] = sc.iota == F(63, 8000)
c["sigma0"] = sc.sigma0 == F(316307, 320000)
c["delta0"] = sc.delta0 == F(1347, 320000) and sc.delta0 > 0
c["iota_alt"] = alt.iota == F(197, 25000)
c["delta0_alt"] = alt.delta0 == F(27, 6400) and alt.delta0 > 0
# sqrt2 enclosure and eps
R_LO = F(141421356, 10 ** 8)
c["sqrt2_lower"] = R_LO * R_LO < 2
c["eps_lower"] = R_LO - GAMMA - sc.d == F(339, 25000000)
c["gamma_plus_d"] = GAMMA + sc.d == F(7071, 5000) and F(7071) ** 2 < 2 * F(5000) ** 2
# s and s' are admissible core sides: Taylor lower bound for ell(1/64)
# ell(t) = cos t + sin t - sin 2t >= (1 - t^2/2) + (t - t^3/6) - 2t = 1 - t - t^2/2 - t^3/6
t = F(1, 64)
ell_lo = 1 - t - t * t / 2 - t ** 3 / 6
c["ell_taylor_value"] = ell_lo == F(1548095, 1572864)
c["s_le_ell"] = S_OFF <= ell_lo and S_ALT <= ell_lo
# W3 range length and nonemptiness
c["range_len"] = sc.d - 2 * sc.iota - 3 * sc.delta0 == F(227271, 320000)
c["d_minus_iota"] = sc.d - sc.iota == F(29229, 40000)
# case (a) of W2: 64(1-d) > V - 1 (in fact > V)
c["W2a_64(1-d)>V"] = 64 * (1 - sc.d) > V and 64 * (1 - alt.d) > V
out["constants"] = {k: bool(v) for k, v in c.items()}
assert all(c.values()), c
print("constants: all", len(c), "exact identities/inequalities hold")

# The Taylor bound ell(t) >= 1 - t - t^2/2 - t^3/6 (own proof, recorded):
# cos t >= 1 - t^2/2, sin t >= t - t^3/6, sin 2t <= 2t for t >= 0.

# ------------------------------------------------------ W2: safe rounding
# exact bound (1 - d sin t)/cos t >= 1 - d sin t >= 1 - d t >= 1 - d/64 for
# 0 <= t <= 1/64 (cos t <= 1 and 1 - d sin t > 0; sin t <= t).  Record a
# rational enclosure of the exact value at t = 1/64 to show the size of slack.
sin_hi = t                      # sin t <= t
sin_lo = t - t ** 3 / 6         # sin t >= t - t^3/6
cos_hi = 1 - t * t / 2 + t ** 4 / 24
cos_lo = 1 - t * t / 2
exact_lo = (1 - sc.d * sin_hi) / cos_hi
exact_hi = (1 - sc.d * sin_lo) / cos_lo
out["W2_exact_bound_at_1/64"] = {"lower": str(exact_lo), "upper": str(exact_hi),
                                 "lower_minus_sigma0": str(exact_lo - sc.sigma0),
                                 "lower_minus_sigma0_float": float(exact_lo - sc.sigma0)}
assert exact_lo > sc.sigma0
print("W2 rounding: exact bound at 1/64 exceeds sigma0 by >= %.3e (safe direction)" % float(exact_lo - sc.sigma0))


# -------------------------------------------- rational rotations with tilt <= 1/64
def rot(u):
    """cos, sin of theta = 2 atan(u); |theta| <= 2|u| so |u| <= 1/128 certifies tilt <= 1/64."""
    u = F(u)
    return ((1 - u * u) / (1 + u * u), 2 * u / (1 + u * u))


# ---------------------------------------- W2 tightness: exact touching pair
u = F(1, 128)
cs, sn = rot(u)
Dy = sc.d
Dx = (1 - Dy * sn) / cs          # separating normal (cos th, sin th) of both squares
z1 = (F(2), F(2))
z2 = (z1[0] + Dx, z1[1] + Dy)
P1, P2 = verts(z1, (cs, sn)), verts(z2, (cs, sn))
tight = {"u": str(u), "Dx": str(Dx), "Dy": str(Dy), "disjoint": interiors_disjoint(P1, P2),
         "inside": inside_box(P1) and inside_box(P2), "Dx_minus_sigma0": str(Dx - sc.sigma0),
         "Dx_minus_sigma0_float": float(Dx - sc.sigma0)}
# shrinking Dx by any positive amount must create overlap
P2b = verts((z2[0] - F(1, 10 ** 9), z2[1]), (cs, sn))
tight["shifted_by_1e-9_overlaps"] = not interiors_disjoint(P1, P2b)
assert tight["disjoint"] and tight["inside"] and tight["shifted_by_1e-9_overlaps"] and Dx > sc.sigma0
out["W2_tight_pair"] = tight
print("W2 tightness: exact touching pair with |Dy| = d, tilt 2atan(1/128), |Dx| - sigma0 = %.3e" % float(Dx - sc.sigma0))

# ---------------------------------------- W2 counterexample attempt (sampling)
rng = random.Random(20260923)
DEN = 10 ** 6
n_try, n_disjoint, worst = 0, 0, None
for it in range(40000):
    u1 = F(rng.randint(-DEN, DEN), DEN * 128)
    u2 = F(rng.randint(-DEN, DEN), DEN * 128)
    if it % 4 == 0:  # extreme tilts
        u1, u2 = F(rng.choice([-1, 1]), 128), F(rng.choice([-1, 1]), 128)
    dy = sc.d * F(rng.randint(-DEN, DEN), DEN)
    if it % 3 == 0:
        dy = sc.d * rng.choice([-1, 1])
    dx = sc.sigma0 * F(rng.randint(0, DEN - 1), DEN)       # |dx| < sigma0
    if it % 5 == 0:
        dx = sc.sigma0 - F(rng.randint(1, 1000), 10 ** 9)
    dx *= rng.choice([-1, 1])
    A = verts((F(2), F(2)), rot(u1))
    B = verts((2 + dx, 2 + dy), rot(u2))
    n_try += 1
    if interiors_disjoint(A, B):
        n_disjoint += 1
    # transposed statement
    A2 = verts((F(2), F(2)), rot(u1))
    B2 = verts((2 + dy, 2 + dx), rot(u2))
    if interiors_disjoint(A2, B2):
        n_disjoint += 1
out["W2_attempt"] = {"pairs_tested": 2 * n_try, "disjoint_pairs_found": n_disjoint,
                     "note": "tilts <= 1/64 (|u|<=1/128), |Dy|<=d, |Dx|<sigma0 (and transposed); any disjoint pair would refute W2"}
assert n_disjoint == 0
print("W2 attempt: %d exact pairs with |Dy|<=d, |Dx|<sigma0: no disjoint pair (W2 not refuted)" % (2 * n_try))

# ------------------------------------------------ W3 / W5 exact bookkeeping
w3 = {}
for k in range(4):
    lo, hi = full_row_range(sc, k)
    Gk = G(sc, k)
    Ck = sc.C(k)
    w3[k] = {"P-": str(lo), "P+": str(hi),
             "P-_formula": lo == k * sc.s + sc.iota + k * sc.delta0,
             "P+_formula": hi == k * sc.s + sc.d - sc.iota - (3 - k) * sc.delta0,
             "inside_cor_packing": k * sc.s < lo <= hi < k * sc.s + sc.d,
             "G_nonempty": Gk[0] < Gk[1],
             "G_strictly_contains_C_both_sides": Gk[0] < Ck[0] and Ck[1] < Gk[1]}
    assert all(v for kk, v in w3[k].items() if kk not in ("P-", "P+")), w3[k]
out["W3"] = w3
w5 = {}
for r in range(4):
    lo, hi = full_row_vertical(sc, r)
    rows = {}
    for l in lo:
        Cl = sc.C(l)
        g = (hi[l], lo[l] + sc.s)
        left = g[0] < Cl[0]
        right = Cl[1] < g[1]
        adj = (l - 1 == r) or (l + 1 == r)
        rows[l] = {"Q-": str(lo[l]), "Q+": str(hi[l]), "contains_C": g[0] <= Cl[0] and Cl[1] <= g[1],
                   "strict_left": left, "strict_right": right, "adjacent_to_r": adj,
                   "claim_ok": (left or right) and (adj or (left and right))}
        assert rows[l]["contains_C"] and rows[l]["claim_ok"]
    extra = length(Y4(sc, r)) - sum(sc.C(l)[1] - sc.C(l)[0] for l in lo)
    w5[r] = {"rows": rows, "Y4_extra_length": str(extra)}
out["W5"] = w5
assert F(w5[3]["Y4_extra_length"]) == F(7821, 160000)
print("W3: P-/P+ formulas, nonempty G_k, strict C_k in G_k: OK; W5: containment/strictness per r OK; Y4 extra at r=3 = 7821/160000")

# ----------------------- W3 counterexample attempt: extremal exact full rows
rows_out = []
for u in [F(0), F(1, 128), F(-1, 128), F(1, 256)]:
    cs, sn = rot(u)
    w = abs(cs) + abs(sn)
    l = 1
    xs = [w / 2]                       # square 0 touches the left wall
    # start at core bottom q = ls (sn >= 0) or q = ls + d (sn < 0) so that the
    # alternating steps dy (with dy*sn >= 0 first) keep q in [ls, ls+d]
    ys = [l * sc.s + sc.s / 2 + (sc.d if sn < 0 else 0)]
    for k in range(1, 4):
        dy = sc.d if k % 2 == 1 else -sc.d
        dy = dy if sn >= 0 else -dy
        dx = (1 - dy * sn) / cs if sn != 0 else F(1)
        # both squares share the orientation; the separating normal is (cs, sn)
        xs.append(xs[-1] + dx)
        ys.append(ys[-1] + dy)
    Ps = [verts((xs[k], ys[k]), (cs, sn)) for k in range(4)]
    ok_pack = all(inside_box(P) for P in Ps) and all(
        interiors_disjoint(Ps[i], Ps[j]) for i in range(4) for j in range(i + 1, 4))
    ps = [x - sc.s / 2 for x in xs]
    qs = [y - sc.s / 2 for y in ys]
    in_class = all(k * sc.s <= ps[k] <= k * sc.s + sc.d for k in range(4)) and all(
        l * sc.s <= q <= l * sc.s + sc.d for q in qs)
    slack = [ps[k] - full_row_range(sc, k)[0] for k in range(4)]
    rows_out.append({"u": str(u), "packing_ok": ok_pack, "cor_packing_ranges_ok": in_class,
                     "p_minus_Pminus": [str(v) for v in slack],
                     "min_slack_float": float(min(slack)), "W3_lower_respected": min(slack) >= 0})
    assert ok_pack and in_class and min(slack) >= 0, rows_out[-1]
out["W3_extremal_rows"] = rows_out
print("W3 attempt: leftmost exact full rows (4 tilts) respect P-_k; min slack %.3e (tight at k=0, t=0)" %
      min(r_["min_slack_float"] for r_ in rows_out))

# ------------- chord >= 1 on vertical lines through the OPEN core (input check)
from kernel import chord_len
chk = []
for u in (F(0), F(1, 1024), F(1, 256), F(1, 128), F(-1, 128)):
    cs, sn = rot(u)
    P = verts((F(2), F(2)), (cs, sn))
    worst = None
    for j in range(0, 201):
        xi = (sc.s / 2) * F(j, 200) - F(1, 10 ** 12) * (1 if j == 200 else 0)
        for sgn in (1, -1):
            L_ = chord_len(P, 0, 2 + sgn * xi)
            worst = L_ if worst is None or L_ < worst else worst
    chk.append({"u": str(u), "min_chord_on_open_core_sample": str(worst), "ge_1": worst >= 1})
    assert worst >= 1
out["chord_ge_1_on_core"] = chk
print("chord >= 1 through the open core: exact sample at 5 tilts, min chord %.9f" % float(min(F(c_["min_chord_on_open_core_sample"]) for c_ in chk)))

with open(os.path.join(HERE, "check_W.json"), "w") as fh:
    json.dump(out, fh, indent=1, default=str)
print("ALL_PASS check_W")
