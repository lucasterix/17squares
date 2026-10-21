#!/usr/bin/env python3
"""Exact (Fraction) checks for the resolution of adversary-struct finding 0:
TEAM-A-R01-STRUCT, Theorem X (1)-(5), disputed step in (5).

Own code; does not import or run any producer or auditor code.
Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/adversary-struct-f0/check_X5.py
Writes check_X5.json next to this file and prints a short summary.

Scope: Parts A, B and E are exact proofs of finitely many rational inequalities.
Parts C and D are exact checks on finite samples/grids; they are sanity checks
of the general analytic arguments written in REPORT.md, not continuum proofs.
"""
from fractions import Fraction as F
from itertools import combinations_with_replacement
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))

V = F(11689, 2500)
GAMMA = V - 4


def constants(s):
    d = V - 4 * s
    iota = (1 - s) / 2
    sigma0 = 1 - d / 64
    delta0 = sigma0 - s
    return d, iota, sigma0, delta0


# ---------------------------------------------------------------- Part A/B
def part_ab():
    out = {}
    s = F(3937, 4000)
    d, iota, sigma0, delta0 = constants(s)
    assert d == F(3693, 5000) and GAMMA == F(1689, 2500)
    assert iota == F(63, 8000) and sigma0 == F(316307, 320000)
    assert delta0 == F(1347, 320000) and delta0 > 0 and iota > 0 and d < s
    out["official"] = {k: str(v) for k, v in
                       dict(s=s, d=d, gamma=GAMMA, iota=iota, sigma0=sigma0, delta0=delta0).items()}
    sp = F(12303, 12500)
    dp, iotap, sigp, delp = constants(sp)
    assert iotap == F(197, 25000) and delp == F(27, 6400) and delp > 0
    out["alternate"] = {k: str(v) for k, v in
                        dict(s=sp, d=dp, iota=iotap, sigma0=sigp, delta0=delp).items()}
    # Part B: ell(t) = cos t + sin t - sin 2t, t = 1/64.
    # Alternating-series bounds for 0 < x < 1: cos x >= 1 - x^2/2,
    # sin x >= x - x^3/6, sin x <= x - x^3/6 + x^5/120.
    t = F(1, 64)
    lb = (1 - t**2 / 2) + (t - t**3 / 6) - (2 * t - (2 * t)**3 / 6 + (2 * t)**5 / 120)
    out["ell_lb_ge_author_taylor_1548095_1572864"] = lb >= F(1548095, 1572864)
    out["ell_1_64_lower_bound"] = str(lb)
    out["ell_lb_minus_s"] = str(lb - s)
    out["ell_lb_ge_s"] = lb >= s
    out["ell_lb_ge_s_alt"] = lb >= sp
    assert lb >= s and lb >= sp
    # monotonicity: ell'(t) <= 1 - 2 cos 2t <= -1 + 4 t^2 < 0 for 0 <= t <= 1/64
    out["ell_derivative_bound_at_1_64"] = str(-1 + 4 * t**2)
    assert -1 + 4 * t**2 < 0
    return out


# ---------------------------------------------------------------- Part C
def chord(c, sn, xi):
    """Exact length of {y : (xi, y) in int R_theta Q}, R_theta Q centred at 0,
    cos theta = c >= 0, sin theta = sn >= 0, c^2 + sn^2 = 1 (clipping)."""
    assert c * c + sn * sn == 1 and c > 0 and sn >= 0
    lo, hi = F(-10**9), F(10**9)
    # |xi c + y sn| < 1/2
    if sn == 0:
        if not abs(xi * c) < F(1, 2):
            return F(0)
    else:
        lo = max(lo, (-F(1, 2) - xi * c) / sn)
        hi = min(hi, (F(1, 2) - xi * c) / sn)
    # |-xi sn + y c| < 1/2
    lo = max(lo, (-F(1, 2) + xi * sn) / c)
    hi = min(hi, (F(1, 2) + xi * sn) / c)
    return max(F(0), hi - lo)


def profile(c, sn, xi):
    w = c + sn
    a = abs(xi)
    if a <= (c - sn) / 2:
        return 1 / c
    if a >= w / 2:
        return F(0)
    return (w / 2 - a) / (sn * c)


def part_c():
    out = {}
    s = F(3937, 4000)
    # rotations with tan(theta/2) = 1/n: theta = 2 atan(1/n) <= 2/n <= 1/64 iff n >= 128
    near = [None, 128, 129, 150, 256, 1000, 10**4]
    n_checked = 0
    min_chord_minus_1 = None
    for n in near:
        if n is None:
            c, sn = F(1), F(0)
        else:
            c, sn = F(n * n - 1, n * n + 1), F(2 * n, n * n + 1)
        for j in range(-40, 41):
            xi = F(j, 40) * s / 2          # includes the closure points +-s/2
            ch = chord(c, sn, xi)
            assert ch == profile(c, sn, xi) or sn == 0
            assert ch >= 1, (n, xi, ch)
            v = ch - 1
            min_chord_minus_1 = v if min_chord_minus_1 is None else min(min_chord_minus_1, v)
            n_checked += 1
    out["near_axis_chord_ge_1_samples"] = n_checked
    out["near_axis_min_chord_minus_1_at_xi_le_s_over_2"] = str(min_chord_minus_1)
    # f-formula: chord > gamma exactly on |xi| < f/2 for any tilt in (0, pi/4]
    ok_f = 0
    for n in [3, 4, 5, 7, 10, 20, 64, 128, 1000]:
        c, sn = F(n * n - 1, n * n + 1), F(2 * n, n * n + 1)
        if sn > c:
            c, sn = sn, c
        w = c + sn
        f = w - GAMMA * (w * w - 1)
        assert chord(c, sn, f / 2) == GAMMA and chord(c, sn, -f / 2) == GAMMA
        for j in range(0, 50):
            xi = F(j, 50) * f / 2
            assert chord(c, sn, xi) > GAMMA and profile(c, sn, xi) == chord(c, sn, xi)
        for j in range(1, 20):
            xi = f / 2 + F(j, 20) * (w / 2 - f / 2)
            assert chord(c, sn, xi) < GAMMA
        ok_f += 1
    out["f_formula_tilts_checked"] = ok_f
    return out


# ---------------------------------------------------------------- Part D
def kidx(i, k):
    """i-th smallest (i=1..3) element of {0,1,2,3} minus {k}."""
    return i - 1 if k >= i else i


def merge(ints):
    ints = sorted((a, b) for a, b in ints if a < b)
    res = []
    for a, b in ints:
        if res and a <= res[-1][1]:
            # open intervals (a1,b1),(a,b) with a <= b1: union is an interval
            # except for the single point b1 when a == b1; measure unaffected
            res[-1] = (res[-1][0], max(res[-1][1], b))
        else:
            res.append((a, b))
    return res


def meas(ints):
    return sum((b - a for a, b in merge(ints)), F(0))


def inter(A, B):
    out = []
    for a, b in A:
        for c, e in B:
            lo, hi = max(a, c), min(b, e)
            if lo < hi:
                out.append((lo, hi))
    return out


def contains(U, lo, hi):
    """open (lo,hi) contained in the union U of open intervals (as a single member)."""
    return any(a <= lo and hi <= b for a, b in U)


def analyse_kappa(s, br):
    d, iota, sigma0, delta0 = constants(s)
    a = [d] + list(br) + [s]
    pieces = [(k, a[k], a[k + 1]) for k in range(4) if a[k] < a[k + 1]]
    m, M = {}, {}
    for i in (1, 2, 3):
        m[i] = min(kidx(i, k) * s + lo for k, lo, hi in pieces)
        M[i] = max(kidx(i, k) * s + hi for k, lo, hi in pieces)
    L, U = {}, {}
    L[1] = max(M[1] - s, iota)
    L[2] = max(M[2] - s, L[1] + sigma0)
    L[3] = max(M[3] - s, L[2] + sigma0)
    U[3] = min(m[3], V - s - iota)
    U[2] = min(m[2], U[3] - sigma0)
    U[1] = min(m[1], U[2] - sigma0)
    Pm = {k: k * s + iota + k * delta0 for k in range(4)}
    Pp = {k: k * s + d - iota - (3 - k) * delta0 for k in range(4)}
    G = [(Pp[k], Pm[k] + s) for k in range(4)]
    C = [(k * s + d, (k + 1) * s) for k in range(4)]
    for k in range(4):
        assert G[k][0] < C[k][0] and C[k][1] < G[k][1]
    strips = [(U[i], L[i] + s) for i in (1, 2, 3)]
    X4 = inter(G, [st for st in strips if st[0] < st[1]])
    res = dict(repair_ok=True, weak_boundary_hit=0)
    # (R1)+(R2): each open image interval J of a piece under k_i lies in
    # (U_i, L_i + s) and in C_{k_i} subset G_{k_i}; hence in X4.
    classical = []
    for k, lo, hi in pieces:
        for i in (1, 2, 3):
            ki = kidx(i, k)
            J = (ki * s + lo, ki * s + hi)
            ok = U[i] <= m[i] <= J[0] and J[1] <= M[i] <= L[i] + s
            ok = ok and C[ki][0] <= J[0] and J[1] <= C[ki][1]
            ok = ok and contains(X4, J[0], J[1])
            if not ok:
                res["repair_ok"] = False
            classical.append(J)
            # boundary of the weak chain actually attained: J[0] == U_i or J[1] == L_i + s
            if J[0] == U[i] or J[1] == L[i] + s:
                res["weak_boundary_hit"] += 1
    # strictness: X4 outside the bands U C_k (the classical set lies in the bands)
    extra = meas(X4) - meas(inter(X4, C))
    res["extra"] = extra
    res["gap1_end"] = contains(X4, s, s + iota) or contains(X4, s + d - iota, s + d)
    res["feasible_recursion"] = all(L[i] <= U[i] for i in (1, 2, 3))
    # classical set covered (as a union) by X4
    res["classical_meas_le"] = meas(inter(classical, X4)) == meas(classical)
    return res


def grid_points(s):
    d, iota, sigma0, delta0 = constants(s)
    pts = {d, s}
    for j in range(1, 8):
        pts.add(d + F(j, 8) * (s - d))
    mid = (s + d) / 2
    pts.update({d + delta0, s - delta0, mid + delta0, mid - delta0, d + (s - d) / 3})
    return sorted(pts)


def part_d(s, tag):
    pts = grid_points(s)
    n = 0
    all_ok = True
    boundary_hits = 0
    kappas_with_hit = 0
    min_extra = None
    gap1 = True
    feas = 0
    cls = True
    for br in combinations_with_replacement(pts, 3):
        r = analyse_kappa(s, br)
        n += 1
        all_ok &= r["repair_ok"]
        boundary_hits += r["weak_boundary_hit"]
        kappas_with_hit += 1 if r["weak_boundary_hit"] else 0
        min_extra = r["extra"] if min_extra is None else min(min_extra, r["extra"])
        gap1 &= r["gap1_end"]
        feas += 1 if r["feasible_recursion"] else 0
        cls &= r["classical_meas_le"]
    d, iota, sigma0, delta0 = constants(s)
    assert all_ok and gap1 and cls and min_extra >= iota
    return dict(tag=tag, grid_points=len(pts), n_kappa=n, recursion_feasible=feas,
                repair_containment_all=all_ok, classical_covered_all=cls,
                gap1_end_interval_in_X4_all=gap1,
                kappas_where_open_image_touches_U_or_L_plus_s=kappas_with_hit,
                touching_image_intervals=boundary_hits,
                min_extra_length_X4_outside_bands=str(min_extra),
                min_extra_over_iota=str(min_extra / iota))


def part_d_example(s):
    """kappa == 1 on all of I: explicit instance where the weak chain's
    endpoint U_1 = m_1 is attained by the inf (not by any generic phase)."""
    d, iota, sigma0, delta0 = constants(s)
    br = (d, s, s)   # a1 = d, a2 = a3 = s: kappa == 1 on (d, s)
    a = [d] + list(br) + [s]
    pieces = [(k, a[k], a[k + 1]) for k in range(4) if a[k] < a[k + 1]]
    assert pieces == [(1, d, s)]
    m1 = min(kidx(1, k) * s + lo for k, lo, hi in pieces)
    M = {i: max(kidx(i, k) * s + hi for k, lo, hi in pieces) for i in (1, 2, 3)}
    m = {i: min(kidx(i, k) * s + lo for k, lo, hi in pieces) for i in (1, 2, 3)}
    U3 = min(m[3], V - s - iota)
    U2 = min(m[2], U3 - sigma0)
    U1 = min(m[1], U2 - sigma0)
    return dict(kappa="1 on (d,s)", m1=str(m1), U1=str(U1), U1_equals_m1=(U1 == m1),
                note="the weak chain m_1 <= x only gives x >= U_1 = d; x = d is not of the form "
                     "0*s + a with a in the open I, so the repair's strictness is needed")


# ---------------------------------------------------------------- Part E
def part_e(s):
    d, iota, sigma0, delta0 = constants(s)
    out = {}
    for r in range(4):
        full = [l for l in range(4) if l != r]
        Qm, Qp = {}, {}
        for l in range(4):
            if l == r:
                continue
            if l == 0:
                Qm[l] = iota
            elif l - 1 == r:
                Qm[l] = l * s
            else:
                Qm[l] = max(l * s, Qm[l - 1] + sigma0)
        for l in reversed(range(4)):
            if l == r:
                continue
            if l == 3:
                Qp[l] = V - s - iota
            elif l + 1 == r:
                Qp[l] = l * s + d
            else:
                Qp[l] = min(l * s + d, Qp[l + 1] - sigma0)
        Gp = [(Qp[l], Qm[l] + s) for l in full]
        C = [(l * s + d, (l + 1) * s) for l in full]
        for (g0, g1), (c0, c1) in zip(Gp, C):
            assert g0 <= c0 and c1 <= g1 and (g0 < c0 or c1 < g1)
        extra = meas(Gp) - meas(C)
        assert extra > 0
        out[str(r)] = str(extra)
    return out


# ---------------------------------------------------------------- Part F
def part_f():
    path = os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")
    D = json.load(open(path))
    L = F(D["L"])
    near, far, amb = [], [], []
    for q in D["squares"]:
        c, sn = abs(F(q["cos"])), abs(F(q["sin"]))
        ratio = min(c, sn) / max(c, sn)       # tan(unsigned tilt)
        # tilt = atan(ratio) <= ratio, so ratio <= 1/64 gives tilt <= 1/64; and
        # tan(1/64) <= (1/64)/(1-(1/64)^2/2) = 128/8191 < 1/63, so ratio > 1/63 gives tilt > 1/64
        if ratio <= F(1, 64):
            near.append(q["i"])
        elif ratio > F(1, 63):
            far.append(q["i"])
        else:
            amb.append(q["i"])
    return dict(L_lt_V=L < V, near_axis=near, n_near=len(near), n_far=len(far), ambiguous=amb,
                outside_fifteen_core_class=len(near) + len(amb) < 15)


def main():
    out = {}
    out["A_B_constants_ell"] = part_ab()
    out["C_chord_profile"] = part_c()
    out["D_repair_grid_official"] = part_d(F(3937, 4000), "official s=3937/4000")
    out["D_repair_grid_alternate"] = part_d(F(12303, 12500), "alternate s'=12303/12500")
    out["D_weak_chain_example"] = part_d_example(F(3937, 4000))
    out["E_Y4_extra_by_r_official"] = part_e(F(3937, 4000))
    out["F_E1_control"] = part_f()
    assert out["E_Y4_extra_by_r_official"]["3"] == "7821/160000"
    assert out["F_E1_control"]["outside_fifteen_core_class"]
    with open(os.path.join(HERE, "check_X5.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=str)
    dd = out["D_repair_grid_official"]
    print("A/B ell(1/64) lower bound - s =", out["A_B_constants_ell"]["ell_lb_minus_s"])
    print("C chord>=1 samples:", out["C_chord_profile"]["near_axis_chord_ge_1_samples"],
          "f-formula tilts:", out["C_chord_profile"]["f_formula_tilts_checked"])
    for key in ("D_repair_grid_official", "D_repair_grid_alternate"):
        dd = out[key]
        print("D", dd["tag"], "kappa:", dd["n_kappa"], "repair ok:", dd["repair_containment_all"],
              "touching:", dd["kappas_where_open_image_touches_U_or_L_plus_s"],
              "min extra/iota:", dd["min_extra_over_iota"])
    print("D example:", out["D_weak_chain_example"]["U1_equals_m1"])
    print("E Y4 extra:", out["E_Y4_extra_by_r_official"])
    fe = out["F_E1_control"]
    print("F E1: L<V", fe["L_lt_V"], "near-axis", fe["n_near"], "ambiguous", fe["ambiguous"])
    print("ALL CHECKS PASS")


if __name__ == "__main__":
    main()
