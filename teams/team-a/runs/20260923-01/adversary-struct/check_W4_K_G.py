"""Audit items 4, 6, 7, 9 (kappa parts) and Theorem X(5): W4, Corollary K,
Proposition G, the classical-full-set containment.

The PROOFS are analytic (AUDIT.md sections W4, K, G).  This script is a
COMPUTED exact cross-check on rational breakpoint grids (a sample of the
continuum of kappa, labelled as such) plus exact checks of the symbolic case
table of AUDIT.md section G, which is what the analytic proof asserts.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.py
Output: check_W4_K_G.json next to this file.
"""
import json, os, sys, itertools
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kernel import (V, GAMMA, S_OFF, S_ALT, Scale, norm, inter, length, contains, member,
                    X3, X4, row_r_bounds, row_r_cover, feasible_W4, kappa_pieces,
                    core_index, classical_full, verts, interiors_disjoint, jumps, K_violation)

R_LO = F(141421356, 10 ** 8)   # R_LO^2 < 2


def gap_free_max(sc, br, k):
    """longest component of [ks, ks+d] minus X4 (closed gap, open X4)."""
    X = X4(sc, br)
    lo, hi = k * sc.s, k * sc.s + sc.d
    pts = [lo]
    comps = []
    cur = lo
    for a, b in X:
        if b <= lo or a >= hi:
            continue
        if a > cur:
            comps.append(min(a, hi) - cur)
        cur = max(cur, b)
    if cur < hi:
        comps.append(hi - cur)
    return max(comps) if comps else F(0)


def propG_ok(sc, br, k):
    X = X4(sc, br)
    left = (k * sc.s, k * sc.s + sc.iota)
    right = (k * sc.s + sc.d - sc.iota, k * sc.s + sc.d)
    return contains(X, left) or contains(X, right)


def regime(sc, br, i):
    """regime of core i: 'lo' = index i-1 throughout, 'hi' = index i
    throughout, ('sw', b) = switch i -> i-1 at b."""
    pcs = kappa_pieces(sc, br)
    k0, k1 = pcs[0][0], pcs[-1][0]
    if k0 >= i:
        return ("lo", None)
    if k1 < i:
        return ("hi", None)
    for pos, a, b in jumps(sc, br):
        if a < i <= b:
            return ("sw", pos)
    raise AssertionError


def table_interval(sc, i, reg):
    """AUDIT.md section G, own case table: an interval that the recursion's
    (U_i, L_i + s) must contain in each regime."""
    s, d, io, sg, de = sc.s, sc.d, sc.iota, sc.sigma0, sc.delta0
    kind, b = reg
    if kind == "sw":
        return ((i - 1) * s + b, i * s + b)
    if kind == "lo":     # index i-1 throughout: m_i = (i-1)s+d, L_i >= iota + (i-1) sigma0
        return ((i - 1) * s + d, i * s + io + (i - 1) * de)
    # index i throughout: M_i = (i+1)s, U_i <= V - s - iota - (3-i) sigma0
    return (i * s + d - io - (3 - i) * de, (i + 1) * s)


def run_grid(sc, pts, tag):
    res = {"tag": tag, "n_kappa": 0, "K_skip": 0, "K_close": 0, "recursion_infeasible": 0,
           "K_iff_recursion": True, "propG_all_kappa": True, "propG_fail_examples": [],
           "table_ok": True, "classical_in_X4": True, "worst_free": F(0), "worst_at": None}
    for br in itertools.combinations_with_replacement(pts, 3):
        br = list(br)
        res["n_kappa"] += 1
        kv = K_violation(sc, br)
        feas = feasible_W4(sc, br)
        if kv == "skip":
            res["K_skip"] += 1
        if kv == "close":
            res["K_close"] += 1
        if not feas:
            res["recursion_infeasible"] += 1
        if (kv is None) != feas:
            res["K_iff_recursion"] = False
            res.setdefault("mismatch", []).append([str(b) for b in br])
        # Prop G for EVERY nondecreasing kappa (admissible or not)
        for k in (1, 2, 3):
            if not propG_ok(sc, br, k):
                res["propG_all_kappa"] = False
                res["propG_fail_examples"].append([[str(b) for b in br], k])
            if kv is None:
                g = gap_free_max(sc, br, k)
                if g > res["worst_free"]:
                    res["worst_free"], res["worst_at"] = g, ([str(b) for b in br], k)
        # own case table vs recursion
        m, M, L, U = row_r_bounds(sc, br)
        for i in (1, 2, 3):
            J = table_interval(sc, i, regime(sc, br, i))
            if not (U[i] <= J[0] and J[1] <= L[i] + sc.s):
                res["table_ok"] = False
        # Theorem X(5): classical full set inside X4 (componentwise, open)
        if kv is None:
            X = X4(sc, br)
            for J in classical_full(sc, br):
                if not contains(X, J):
                    res["classical_in_X4"] = False
    res["worst_free"] = str(res["worst_free"])
    res["d_minus_iota"] = str(sc.d - sc.iota)
    res["propG_fail_examples"] = res["propG_fail_examples"][:5]
    return res


out = {}
sc, alt = Scale(S_OFF), Scale(S_ALT)

# grid 1: the producer's 9-point grid (for comparison of counts only)
pts9 = [sc.d + (sc.s - sc.d) * F(i, 8) for i in range(9)]
out["grid9"] = run_grid(sc, pts9, "producer grid, 9 points (comparison)")
# grid 2: 33 equispaced points plus delta0-adversarial points
pts = sorted(set([sc.d + (sc.s - sc.d) * F(i, 32) for i in range(33)] +
                 [sc.d + sc.delta0 * j for j in (1, 2, 3)] + [sc.s - sc.delta0 * j for j in (1, 2, 3)] +
                 [(sc.d + sc.s) / 2 + sc.delta0 * F(j, 2) for j in (-3, -2, -1, 1, 2, 3)] +
                 [(sc.d + sc.s) / 2 + sc.delta0 - F(1, 10 ** 9), (sc.d + sc.s) / 2 - sc.delta0 + F(1, 10 ** 9)]))
out["grid_fine"] = run_grid(sc, pts, "own grid, %d points incl. delta0-spaced pairs" % len(pts))
pts_alt = [alt.d + (alt.s - alt.d) * F(i, 16) for i in range(17)]
out["grid_alt"] = run_grid(alt, pts_alt, "scale s', 17 points")

for key in ("grid9", "grid_fine", "grid_alt"):
    g = out[key]
    print("%-9s kappas=%d skip=%d close=%d recursion-infeasible=%d K<=>recursion=%s PropG(all kappa)=%s table=%s X(5)=%s worst_free=%s (d-iota=%s)" % (
        key, g["n_kappa"], g["K_skip"], g["K_close"], g["recursion_infeasible"], g["K_iff_recursion"],
        g["propG_all_kappa"], g["table_ok"], g["classical_in_X4"], g["worst_free"], g["d_minus_iota"]))
    assert g["propG_all_kappa"] and g["table_ok"] and g["classical_in_X4"]
    assert F(g["worst_free"]) <= F(g["d_minus_iota"])

# Prop G margin (exact): f_j >= sqrt2 - gamma > R_LO - gamma ; margin over d - iota
for name, S in (("s", sc), ("s'", alt)):
    # lower bound of f_j - (d - iota) = (sqrt2 - gamma - d) + iota; at s the eps
    # term is positive (margin > iota), at s' it is negative (margin in (0, iota'))
    marg = (R_LO - GAMMA) - (S.d - S.iota)
    eps_sign = "positive" if (GAMMA + S.d) ** 2 < 2 else "negative"
    out["margin_" + name] = {"lower_bound_of_f_minus_(d-iota)": str(marg), "positive": marg > 0,
                             "exceeds_iota": marg > S.iota, "eps_sign": eps_sign, "float": float(marg)}
    assert marg > 0
    if name == "s":
        assert marg > S.iota and eps_sign == "positive"
    else:
        assert eps_sign == "negative"   # (gamma+d')^2 > 2: exact
    print("Prop G margin at %s: f_j-(d-iota) > %s = %.6e (>0: %s, >iota: %s, eps %s)" % (
        name, marg, float(marg), marg > 0, marg > S.iota, eps_sign))

# ------------- Corollary K sharpness: skip realized by abstract disjoint s-cores
astar = (sc.d + sc.s) / 2
br_skip = [astar, astar, sc.s]          # kappa = 0 on (d, a*), 2 on (a*, s)
p = [astar, sc.s + astar, 3 * sc.s + sc.d / 2]
ok = True
for j in range(1, 400):
    a = sc.d + (sc.s - sc.d) * F(j, 400)
    if a == astar:
        continue
    kap = 0 if a < astar else 2
    for i in (1, 2, 3):
        x = core_index(i, kap) * sc.s + a
        if not (p[i - 1] < x < p[i - 1] + sc.s):
            ok = False
disjoint_cores = all(p[i] + sc.s <= p[i + 1] for i in range(2))
out["K_skip_abstract"] = {"kappa": "0 on (d,a*), 2 on (a*,s), a*=(s+d)/2", "p": [str(x) for x in p],
                          "probes_ok_on_399_phases": ok, "cores_disjoint": disjoint_cores,
                          "separation_p2_minus_p1": str(p[1] - p[0]), "sigma0": str(sc.sigma0),
                          "violates_W2": p[1] - p[0] < sc.sigma0,
                          "recursion_detects": not feasible_W4(sc, br_skip)}
assert ok and disjoint_cores and p[1] - p[0] < sc.sigma0 and not feasible_W4(sc, br_skip)
# actual squares: centres (p_i + s/2, rs + s/2 + e_i), |e_i - e_j| <= d, tilts <= 1/64
def rot(u):
    u = F(u)
    return ((1 - u * u) / (1 + u * u), 2 * u / (1 + u * u))
cnt = 0
for u1 in (F(-1, 128), F(0), F(1, 128)):
    for u2 in (F(-1, 128), F(0), F(1, 128)):
        for e in (-sc.d, -sc.d / 2, F(0), sc.d / 2, sc.d):
            A = verts((p[0] + sc.s / 2, F(2)), rot(u1))
            B = verts((p[1] + sc.s / 2, 2 + e), rot(u2))
            if interiors_disjoint(A, B):
                cnt += 1
out["K_skip_actual_squares_disjoint_count"] = cnt
assert cnt == 0
print("Cor K sharpness: skip 0->2 realized by abstract disjoint s-cores (separation s < sigma0); 45 actual-square pairs all overlap")

with open(os.path.join(HERE, "check_W4_K_G.json"), "w") as fh:
    json.dump(out, fh, indent=1, default=str)
print("ALL_PASS check_W4_K_G")
