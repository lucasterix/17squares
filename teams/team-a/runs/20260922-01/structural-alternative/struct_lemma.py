"""Exact checker for Lemma W / Theorem X / Proposition G (family A-STRUCT).

All decisions use fractions.Fraction.  Nothing here is a packing; the objects
tested are relaxation witnesses of earlier rounds (see REPORT.md, STRUCT.md).

Scale: V = 11689/2500, gamma = V-4; core side s (official 3937/4000, or the
alternate 12303/12500), d = V-4s.  New constants:
    iota    = (1-s)/2          wall inset of a core (full width w >= 1 > s)
    sigma_0 = 1 - d/64         minimal centre separation of two near-axis
                               squares whose centres differ vertically by <= d
    delta_0 = sigma_0 - s      minimal gap between two consecutive cores of a row

Conventions: cores are OPEN boxes (p,p+s)x(q,q+s); bands C_k=(ks+d,(k+1)s) are
open; kappa is a nondecreasing step function on I=(d,s) with breakpoints
d = a0 <= a1 <= a2 <= a3 <= a4 = s, kappa = k on (a_k, a_{k+1}); a knot of a
chord function is never probed (one-sided affine limits on knot-free open
sub-intervals), an axis-parallel projection endpoint is a closed edge, not an
interior chord.

Replay:  /opt/homebrew/bin/python3 struct_lemma.py   -> struct_tests.json
"""
from fractions import Fraction as F
import json, sys, os

V = F(11689, 2500)
GAMMA = V - 4
assert GAMMA == F(1689, 2500)
HERE = os.path.dirname(os.path.abspath(__file__))


class Scale:
    def __init__(self, s):
        self.s = F(s)
        self.d = V - 4 * self.s
        assert 0 < self.d < self.s < 1 and 4 * self.s < V < 5 * self.s
        self.iota = (1 - self.s) / 2
        self.sigma0 = 1 - self.d / 64          # <= (1 - d sin t)/cos t for all |t| <= 1/64
        self.delta0 = self.sigma0 - self.s
        assert self.delta0 > 0
        self.I = (self.d, self.s)
        self.C = [(k * self.s + self.d, (k + 1) * self.s) for k in range(4)]
        self.B = [(j + GAMMA, F(j + 1)) for j in range(4)]


# ----------------------------------------------------------------------------
# interval utilities (open intervals as (lo,hi) with lo<hi; lists kept disjoint)
def normalize(ivs):
    ivs = sorted((lo, hi) for lo, hi in ivs if lo < hi)
    out = []
    for lo, hi in ivs:
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def intersect(A, B):
    out = []
    for a in A:
        for b in B:
            lo, hi = max(a[0], b[0]), min(a[1], b[1])
            if lo < hi:
                out.append((lo, hi))
    return normalize(out)


def total_length(ivs):
    return sum(hi - lo for lo, hi in ivs)


# ----------------------------------------------------------------------------
# Lemma W bounds
def full_row_bounds(sc):
    """(W3) P^-_k <= p_{k,l} <= P^+_k for every full row l and column k."""
    s, d, iota, sig = sc.s, sc.d, sc.iota, sc.sigma0
    Pm = [None] * 4
    PM = [None] * 4
    Pm[0] = max(F(0), iota)
    for k in range(1, 4):
        Pm[k] = max(k * s, Pm[k - 1] + sig)
    PM[3] = min(3 * s + d, V - s - iota)
    for k in range(2, -1, -1):
        PM[k] = min(k * s + d, PM[k + 1] - sig)
    for k in range(4):
        assert k * s <= Pm[k] <= PM[k] <= k * s + d
    return Pm, PM


def full_row_guaranteed(sc):
    """G_k: x-interval contained in every full-row column-k core."""
    Pm, PM = full_row_bounds(sc)
    return [(PM[k], Pm[k] + sc.s) for k in range(4)]


def kappa_pieces(sc, breaks):
    """breaks = [a1,a2,a3]; returns list of (lo,hi,k) with kappa=k on (lo,hi)."""
    a = [sc.d] + [F(b) for b in breaks] + [sc.s]
    assert all(a[i] <= a[i + 1] for i in range(4)), "kappa must be nondecreasing"
    return [(a[k], a[k + 1], k) for k in range(4) if a[k] < a[k + 1]]


def row_r_bounds(sc, breaks):
    """(W4) bounds L_i <= p^(i) <= U_i for the three row-r cores (ordered by x).
    Core i (i=1,2,3) has probe index k_i(a) = the i-th smallest element of
    {0,1,2,3} \\ {kappa(a)}.  It contains k_i(a)s+a for every generic a, hence
    p^(i) <= inf (k_i s + a) and p^(i)+s >= sup (k_i s + a).  Then walls and
    sigma_0-separation are chained."""
    s, d, iota, sig = sc.s, sc.d, sc.iota, sc.sigma0
    pieces = kappa_pieces(sc, breaks)
    inf_ = [None] * 3
    sup_ = [None] * 3
    for lo, hi, kap in pieces:
        ks = [k for k in range(4) if k != kap]
        for i in range(3):
            v_lo, v_hi = ks[i] * s + lo, ks[i] * s + hi
            inf_[i] = v_lo if inf_[i] is None else min(inf_[i], v_lo)
            sup_[i] = v_hi if sup_[i] is None else max(sup_[i], v_hi)
    Lb = [sup_[i] - s for i in range(3)]          # p^(i) >= sup - s
    Ub = [inf_[i] for i in range(3)]              # p^(i) <= inf
    # walls and separation chains
    Lb[0] = max(Lb[0], iota)
    Lb[1] = max(Lb[1], Lb[0] + sig)
    Lb[2] = max(Lb[2], Lb[1] + sig)
    Ub[2] = min(Ub[2], V - s - iota)
    Ub[1] = min(Ub[1], Ub[2] - sig)
    Ub[0] = min(Ub[0], Ub[1] - sig)
    return Lb, Ub


def kappa_feasible(sc, breaks):
    """False when Lemma W leaves no admissible position for some row-r core."""
    Lb, Ub = row_r_bounds(sc, breaks)
    return all(Lb[i] <= Ub[i] for i in range(3))


def row_r_guaranteed(sc, breaks):
    Lb, Ub = row_r_bounds(sc, breaks)
    return [(Ub[i], Lb[i] + sc.s) for i in range(3)]


def classical_full_set(sc, breaks):
    """{a+ks : a in I, k != kappa(a)} (open pieces)."""
    out = []
    for lo, hi, kap in kappa_pieces(sc, breaks):
        for k in range(4):
            if k != kap:
                out.append((k * sc.s + lo, k * sc.s + hi))
    return normalize(out)


def X_sets(sc, breaks):
    G = normalize(full_row_guaranteed(sc))
    Rr = normalize(row_r_guaranteed(sc, breaks))
    X4 = intersect(G, Rr)
    return G, Rr, X4


def full_col_vertical_bounds(sc, r):
    """(W5) Q^-_l <= q_{k,l} <= Q^+_l for full rows l != r, chained through
    consecutive full rows only (row r is skipped: no vertical information is
    assumed about the row-r square of the column)."""
    s, d, iota, sig = sc.s, sc.d, sc.iota, sc.sigma0
    Qm, QM = [None] * 4, [None] * 4
    for l in range(4):
        if l == r:
            continue
        lower = l * s
        if l == 0:
            lower = max(lower, iota)
        elif l - 1 != r:
            lower = max(lower, Qm[l - 1] + sig)
        Qm[l] = lower
    for l in range(3, -1, -1):
        if l == r:
            continue
        upper = l * s + d
        if l == 3:
            upper = min(upper, V - s - iota)
        elif l + 1 != r:
            upper = min(upper, QM[l + 1] - sig)
        QM[l] = upper
    return Qm, QM


def Y4_set(sc, r):
    Qm, QM = full_col_vertical_bounds(sc, r)
    return normalize([(QM[l], Qm[l] + sc.s) for l in range(4) if l != r])


# ----------------------------------------------------------------------------
# square geometry (exact)
def unit_frame(u):
    c, sn = F(u[0]), F(u[1])
    assert c * c + sn * sn == 1
    return (c, sn)


def width(u):
    return abs(u[0]) + abs(u[1])


def fat_length(u):
    w = width(u)
    return w - GAMMA * (w * w - 1)


def vertices(z, u):
    c, sn = u
    x, y = z
    return [(x + (a * c - b * sn) / 2, y + (a * sn + b * c) / 2)
            for a, b in [(1, 1), (1, -1), (-1, -1), (-1, 1)]]


def chord_at(P, axis, level):
    """Open chord of the convex polygon P on the line {coordinate[axis]=level};
    returns (lo,hi) of the other coordinate, or None when the line misses the
    open projection.  Used only at non-knot levels."""
    other = 1 - axis
    zs = [p[axis] for p in P]
    if not (min(zs) < level < max(zs)):
        return None
    out = []
    for a, b in zip(P, P[1:] + P[:1]):
        if a[axis] == b[axis]:
            continue
        t = (level - a[axis]) / (b[axis] - a[axis])
        if 0 <= t <= 1:
            out.append(a[other] + t * (b[other] - a[other]))
    return (min(out), max(out))


def chord_len(P, axis, level):
    ch = chord_at(P, axis, level)
    return F(0) if ch is None else ch[1] - ch[0]


def knots(P, axis):
    return sorted(set(p[axis] for p in P))


def sup_chord_sum(polys, axis, lo, hi):
    """sup over the open interval (lo,hi) of the sum of chord lengths.  Each
    chord length is concave and continuous on the closed projection and zero
    outside, hence piecewise affine with knots at vertex coordinates: the sup
    is the max over the closed interval endpoints and interior knots of the
    (continuous) sum, evaluated as limits, i.e. at the points themselves."""
    pts = {lo, hi}
    for P in polys:
        for k in knots(P, axis):
            if lo < k < hi:
                pts.add(k)
    best, arg = F(0), None
    for t in sorted(pts):
        # continuity: value at a knot equals the one-sided limits
        v = sum(chord_len(P, axis, t) if lo < t < hi else limit_len(P, axis, t, lo, hi) for P in polys)
        if v > best:
            best, arg = v, t
    return best, arg


def limit_len(P, axis, t, lo, hi):
    """one-sided limit of the chord length at an endpoint of (lo,hi)."""
    other = 1 - axis
    eps = None
    ks = knots(P, axis)
    # choose a probe strictly inside (lo,hi), closer to t than any knot
    cands = [abs(k - t) for k in ks if k != t] + [hi - lo]
    step = min(cands) / 4
    probe = t + step if t == lo else t - step
    ch = chord_at(P, axis, probe)
    if ch is None:
        return F(0)
    # chord length is affine between knots: extrapolate linearly to t
    probe2 = t + 2 * step if t == lo else t - 2 * step
    l1 = chord_len(P, axis, probe)
    l2 = chord_len(P, axis, probe2)
    return l1 - (l2 - l1)  # value at t by affine extrapolation (step apart)


def windows_ok(P, axis, lo, hi):
    """On every knot-free open sub-interval of (lo,hi) where the line meets the
    open projection, the chord must lie in ONE closed window [m,m+gamma].
    Returns (ok, detail).  Endpoints lo/hi of the chord are affine on each
    sub-interval; extremes are at its ends (one-sided limits = affine values)."""
    other = 1 - axis
    pts = sorted({lo, hi} | {k for k in knots(P, axis) if lo < k < hi})
    zs = [p[axis] for p in P]
    plo, phi = min(zs), max(zs)
    for a, b in zip(pts, pts[1:]):
        mid = (a + b) / 2
        if not (plo < mid < phi):
            continue
        # affine pieces: compute chord ends at two interior points, extrapolate
        step = (b - a) / 4
        c1 = chord_at(P, axis, a + step)
        c2 = chord_at(P, axis, a + 2 * step)
        end_a = (2 * c1[0] - c2[0], 2 * c1[1] - c2[1])
        end_b = (c1[0] + 3 * (c2[0] - c1[0]), c1[1] + 3 * (c2[1] - c1[1]))
        cl = min(end_a[0], end_b[0])
        ch = max(end_a[1], end_b[1])
        ms = [m for m in range(5) if m <= cl and ch <= m + GAMMA]
        if not ms:
            return False, {"subinterval": (a, b), "chord_hull": (cl, ch)}
    return True, None


# ----------------------------------------------------------------------------
def analyse(sc, r, breaks, squares, name):
    """squares: list of dicts {z:(x,y), u:(c,s)}; returns a report dict."""
    s, d = sc.s, sc.d
    assert kappa_feasible(sc, breaks), "kappa excluded by Lemma W"
    G, Rr, X4 = X_sets(sc, breaks)
    Y4 = Y4_set(sc, r)
    classical = classical_full_set(sc, breaks)
    Ccl = normalize([(l * s + d, (l + 1) * s) for l in range(4) if l != r])
    assert intersect(classical, X4) == classical, "X4 must contain the classical full set"
    assert intersect(Ccl, Y4) == Ccl, "Y4 must contain the classical full rows"
    rep = {"name": name, "scale_s": str(s), "d": str(d), "r": r, "breaks": [str(F(b)) for b in breaks],
           "iota": str(sc.iota), "sigma0": str(sc.sigma0), "delta0": str(sc.delta0),
           "G_k": [[str(a), str(b)] for a, b in full_row_guaranteed(sc)],
           "row_r_guaranteed": [[str(a), str(b)] for a, b in Rr],
           "X4": [[str(a), str(b)] for a, b in X4],
           "X4_new_length": str(total_length(X4) - total_length(classical)),
           "Y4": [[str(a), str(b)] for a, b in Y4],
           "Y4_new_length": str(total_length(Y4) - total_length(Ccl)),
           "squares": []}
    polys = []
    overall_ok = True
    for j, q in enumerate(squares):
        u = unit_frame(q["u"])
        z = (F(q["z"][0]), F(q["z"][1]))
        P = vertices(z, u)
        assert all(0 <= t <= V for p in P for t in p), "square not inside the container"
        polys.append(P)
        w, f = width(u), fat_length(u)
        A = (z[0] - f / 2, z[0] + f / 2)
        Ay = (z[1] - f / 2, z[1] + f / 2)
        ovx = intersect([A], X4)
        ovy = intersect([Ay], Y4)
        ovx_cl = intersect([A], classical)
        ovy_cl = intersect([Ay], Ccl)
        sq = {"z": [str(z[0]), str(z[1])], "u": [str(u[0]), str(u[1])], "w": str(w), "f": str(f),
              "A_x": [str(A[0]), str(A[1])], "A_y": [str(Ay[0]), str(Ay[1])],
              "A_x_meets_X4": [[str(a), str(b)] for a, b in ovx],
              "A_x_meets_classical_full_set": [[str(a), str(b)] for a, b in ovx_cl],
              "A_y_meets_Y4": [[str(a), str(b)] for a, b in ovy],
              "A_y_meets_classical_full_rows": [[str(a), str(b)] for a, b in ovy_cl],
              "violation_length_x": str(total_length(ovx)), "violation_length_y": str(total_length(ovy))}
        # certificate: one rational x in A ∩ X4 with chord > gamma, listing the guaranteed cores
        if ovx:
            lo, hi = max(ovx, key=lambda iv: iv[1] - iv[0])
            x0 = (lo + hi) / 2
            ch = chord_len(P, 0, x0)
            Pm, PM = full_row_bounds(sc)
            k = [k for k in range(4) if PM[k] < x0 < Pm[k] + s]
            Lb, Ub = row_r_bounds(sc, breaks)
            ii = [i + 1 for i in range(3) if Ub[i] < x0 < Lb[i] + s]
            assert k and ii and ch > GAMMA
            sq["certificate_x"] = {"x": str(x0), "chord_of_Q": str(ch), "chord_minus_gamma": str(ch - GAMMA),
                                   "full_row_column_guaranteed": k, "row_r_core_guaranteed": ii,
                                   "line_total_lower_bound": str(4 + ch), "V": str(V)}
            overall_ok = False
        if ovy:
            lo, hi = max(ovy, key=lambda iv: iv[1] - iv[0])
            y0 = (lo + hi) / 2
            ch = chord_len(P, 1, y0)
            assert ch > GAMMA
            sq["certificate_y"] = {"y": str(y0), "chord_of_Q": str(ch), "chord_minus_gamma": str(ch - GAMMA)}
            overall_ok = False
        rep["squares"].append(sq)
    # full Theorem X budget checks (sums and windows) on X4, G (3 chords) and Y4
    checks = []
    for lo, hi in X4:
        sm, arg = sup_chord_sum(polys, 0, lo, hi)
        win = [windows_ok(P, 0, lo, hi) for P in polys]
        ok = sm <= GAMMA and all(w[0] for w in win)
        checks.append({"set": "X4", "interval": [str(lo), str(hi)], "sup_sum": str(sm), "budget": str(GAMMA),
                       "windows_ok": [w[0] for w in win], "ok": ok})
        overall_ok = overall_ok and ok
    for lo, hi in G:
        sm, arg = sup_chord_sum(polys, 0, lo, hi)
        ok = sm <= 1 + GAMMA
        checks.append({"set": "X3=G", "interval": [str(lo), str(hi)], "sup_sum": str(sm), "budget": str(1 + GAMMA), "ok": ok})
        overall_ok = overall_ok and ok
    for lo, hi in Y4:
        sm, arg = sup_chord_sum(polys, 1, lo, hi)
        win = [windows_ok(P, 1, lo, hi) for P in polys]
        ok = sm <= GAMMA and all(w[0] for w in win)
        checks.append({"set": "Y4", "interval": [str(lo), str(hi)], "sup_sum": str(sm), "budget": str(GAMMA),
                       "windows_ok": [w[0] for w in win], "ok": ok})
        overall_ok = overall_ok and ok
    rep["budget_checks"] = checks
    rep["satisfies_theorem_X"] = overall_ok
    return rep


def prop_G_check(sc, breaks):
    """Prop G: for k=1,2,3, X4 contains (ks, ks+iota) or (ks+d-iota, ks+d).
    Returns None when kappa itself is excluded by Lemma W (no core positions)."""
    if not kappa_feasible(sc, breaks):
        return None
    G, Rr, X4 = X_sets(sc, breaks)
    s, d, iota = sc.s, sc.d, sc.iota
    res = []
    for k in (1, 2, 3):
        left = (k * s, k * s + iota)
        right = (k * s + d - iota, k * s + d)
        cl = intersect([left], X4) == [left]
        cr = intersect([right], X4) == [right]
        gap_components = intersect([(k * s, k * s + d)], complement(X4, F(0), V))
        longest = max((hi - lo for lo, hi in gap_components), default=F(0))
        res.append({"k": k, "left_end_in_X4": cl, "right_end_in_X4": cr,
                    "longest_free_component_in_gap": str(longest), "d_minus_iota": str(d - iota),
                    "ok": (cl or cr) and longest <= d - iota})
    return res


def complement(ivs, lo, hi):
    out = []
    cur = lo
    for a, b in ivs:
        if a > cur:
            out.append((cur, a))
        cur = max(cur, b)
    if cur < hi:
        out.append((cur, hi))
    return out


# ----------------------------------------------------------------------------
def main():
    s_off = F(3937, 4000)
    off = Scale(s_off)
    alt = Scale(F(12303, 12500))
    d = off.d
    out = {"constants": {"V": str(V), "gamma": str(GAMMA), "s": str(off.s), "d": str(d),
                         "iota": str(off.iota), "sigma0": str(off.sigma0), "delta0": str(off.delta0),
                         "s_prime": str(alt.s), "d_prime": str(alt.d), "iota_prime": str(alt.iota),
                         "delta0_prime": str(alt.delta0)},
           "tests": []}
    # sqrt2 enclosure and eps for the record
    R_LO = F(141421356, 10 ** 8)
    assert R_LO * R_LO < 2
    eps_lo = R_LO - GAMMA - d
    out["constants"]["eps_lower_bound"] = str(eps_lo)
    assert d - off.iota < R_LO - GAMMA  # gap minus inset is shorter than every fat interval

    # 1. thm:negative single square: missing cell (0,0): r=0, kappa == 0 (a1=a2=a3=s)
    sq = [{"z": (F(67, 50), F(67, 50)), "u": (F(21, 29), F(20, 29))}]
    out["tests"].append(analyse(off, 0, [off.s, off.s, off.s], sq, "thm:negative single square, class (0,0)"))

    # 2. PAIR-WITNESS: r=3, kappa=1 on (d,(s+d)/2), 2 on ((s+d)/2,s)
    cut = (off.s + d) / 2
    z1 = (F(4556719, 3364000), F(112277907, 33640000))
    u1 = (F(21, 29), F(20, 29))
    z2 = (V - z1[0], z1[1])
    u2 = (u1[0], -u1[1])
    assert z2[0] == F(55859997, 16820000)
    out["tests"].append(analyse(off, 3, [d, cut, off.s], [{"z": z1, "u": u1}, {"z": z2, "u": u2}], "PAIR-WITNESS (master r2), classes (1,3),(2,3)"))

    # 3. N1 near miss: r=3, kappa == 1 (breaks d,s,s)
    n1 = [{"z": (F(817, 500), F(3981, 1000)), "u": (F(45, 53), F(28, 53))},
          {"z": (F(64462854031, 19404500000), F(16689, 5000)), "u": (F(697, 985), F(696, 985))}]
    out["tests"].append(analyse(off, 3, [d, off.s, off.s], n1, "family-C near miss N1"))

    # 4. s' witness at the alternate scale: r=3, kappa == 1
    alt_sq = [{"z": (F(817, 500), F(3981, 1000)), "u": (F(45, 53), F(28, 53))},
              {"z": (F(332203, 100000), F(667561, 200000)), "u": (F(4059, 5741), F(4060, 5741))}]
    out["tests"].append(analyse(alt, 3, [alt.d, alt.s, alt.s], alt_sq, "family-C exact R witness at s'=12303/12500"))

    # Prop G: exhaustive over kappa TYPES is impossible (continuum of breakpoints); check the
    # case analysis of STRUCT.md on a grid of breakpoint triples (COMPUTED sample, the proof is in STRUCT.md)
    grid = []
    pts = [off.d + (off.s - off.d) * F(i, 8) for i in range(9)]
    for a1 in pts:
        for a2 in pts:
            for a3 in pts:
                if a1 <= a2 <= a3:
                    grid.append([a1, a2, a3])
    propG_all_ok = True
    worst = None
    excluded_kappa = []
    for br in grid:
        res = prop_G_check(off, br)
        if res is None:
            excluded_kappa.append([str(b) for b in br])
            continue
        for rres in res:
            if not rres["ok"]:
                propG_all_ok = False
            L = F(rres["longest_free_component_in_gap"])
            if worst is None or L > worst[0]:
                worst = (L, [str(b) for b in br], rres["k"])
    out["propG_grid"] = {"breakpoint_triples_tested": len(grid), "kappa_excluded_by_W": len(excluded_kappa),
                         "kappa_excluded_examples": excluded_kappa[:6], "all_ok": propG_all_ok,
                         "worst_free_component_in_a_gap": str(worst[0]), "at_breaks": worst[1], "k": worst[2],
                         "d_minus_iota": str(d - off.iota), "sqrt2_minus_gamma_lower": str(R_LO - GAMMA)}
    # also at s'
    propG_alt_ok = all(r_["ok"] for br in [[alt.d, alt.s, alt.s], [alt.d, (alt.s + alt.d) / 2, alt.s], [alt.s] * 3, [alt.d] * 3]
                       for r_ in (prop_G_check(alt, br) or []))
    out["propG_grid"]["alt_scale_sample_ok"] = propG_alt_ok

    path = os.path.join(HERE, "struct_tests.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    # summary
    print("constants:", {k: out["constants"][k] for k in ("iota", "sigma0", "delta0", "eps_lower_bound")})
    for t in out["tests"]:
        print("---", t["name"])
        print("  X4 new length beyond classical full set:", t["X4_new_length"], " Y4 new:", t["Y4_new_length"])
        for j, sq in enumerate(t["squares"]):
            print(f"  Q{j+1}: A_x={sq['A_x']}  viol_x={sq['violation_length_x']}  viol_y={sq['violation_length_y']}")
            if "certificate_x" in sq:
                c = sq["certificate_x"]
                print(f"     cert x={c['x']} ({float(F(c['x'])):.6f}): chord-gamma={c['chord_minus_gamma']} ({float(F(c['chord_minus_gamma'])):.6f}); full cols {c['full_row_column_guaranteed']} + row-r core {c['row_r_core_guaranteed']}")
        bad = [c for c in t["budget_checks"] if not c["ok"]]
        print("  budget checks:", len(t["budget_checks"]), "failing:", len(bad), " satisfies Theorem X:", t["satisfies_theorem_X"])
    print("Prop G grid:", out["propG_grid"])
    print("written", path)


if __name__ == "__main__":
    main()
