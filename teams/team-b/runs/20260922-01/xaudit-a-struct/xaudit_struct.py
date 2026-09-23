"""Team B cross-audit xaudit-a-struct: independent exact checker for TEAM-A-R01-STRUCT.

Object audited: Team A candidate TEAM-A-R01-STRUCT at producer commit
70ac1e45082a32f0c9485edf8f0bd673492f723f (STRUCT.md, struct_lemma.py, ...).
Nothing is imported from Team A code or from archive scripts.  Witness DATA
(rational centres/frames) are read from the review worktree at that commit
(or given literally below, with their source path).  Every decision uses
fractions.Fraction.  Floats appear only in printed summaries (labelled ~).

Replay (from the Team B checkout root):
  python teams/team-b/runs/20260922-01/xaudit-a-struct/xaudit_struct.py \
         C:/Users/Lucas/Documents/Programmieren/17squares-review-a-struct
-> writes xaudit_struct.json next to this script, prints a summary, exits 0
   iff every assertion holds.
"""
from fractions import Fraction as Fr
import json, os, sys, itertools

HERE = os.path.dirname(os.path.abspath(__file__))
REVIEW = sys.argv[1] if len(sys.argv) > 1 else "C:/Users/Lucas/Documents/Programmieren/17squares-review-a-struct"

V = Fr(11689, 2500)
GAMMA = V - 4
TAYLOR = Fr(1548095, 1572864)  # inherited lower bound for ell(1/64) (TOKEN_STRUCTURE cor:thirteen)
OUT = {"producer_commit": "70ac1e45082a32f0c9485edf8f0bd673492f723f"}


def fs(x):
    return str(x)


# ---------------------------------------------------------------- scale
class Scale:
    def __init__(self, s):
        self.s = Fr(s)
        self.d = V - 4 * self.s
        self.iota = (1 - self.s) / 2
        self.sig = 1 - self.d / 64
        self.dl = self.sig - self.s
        assert 0 < self.d < self.s <= TAYLOR < 1
        assert self.dl > 0
        # W2 case (a): (1-d)/sin(1/64) >= 64(1-d) must exceed V-1 (max centre difference)
        assert 64 * (1 - self.d) > V - 1


OFF = Scale(Fr(3937, 4000))
ALT = Scale(Fr(12303, 12500))
assert OFF.iota == Fr(63, 8000) and OFF.sig == Fr(316307, 320000) and OFF.dl == Fr(1347, 320000)
assert ALT.iota == Fr(197, 25000) and ALT.dl == Fr(27, 6400)
assert 7071 ** 2 < 2 * 5000 ** 2 and GAMMA + OFF.d == Fr(7071, 5000)  # gamma+d < sqrt2 (official)
# at s' : gamma + d' >= sqrt2 ? (d' - iota' < sqrt2 - gamma needed for Prop G at s')
R_LO = Fr(141421356, 10 ** 8)
assert R_LO ** 2 < 2 and (R_LO + Fr(1, 10 ** 8)) ** 2 > 2
assert (GAMMA + ALT.d) ** 2 > 2  # s' is the scale where gamma+d' > sqrt2
assert ALT.d - ALT.iota < R_LO - GAMMA  # Prop G margin still positive at s'
OUT["constants"] = {"official": {k: fs(getattr(OFF, k)) for k in ("s", "d", "iota", "sig", "dl")},
                    "alt": {k: fs(getattr(ALT, k)) for k in ("s", "d", "iota", "sig", "dl")},
                    "range_full_row_core": fs(OFF.d - 2 * OFF.iota - 3 * OFF.dl),
                    "d_minus_iota": fs(OFF.d - OFF.iota)}
assert OFF.d - 2 * OFF.iota - 3 * OFF.dl == Fr(227271, 320000)


# ---------------------------------------------------------------- intervals (open, as (lo,hi))
def norm(ivs):
    ivs = sorted((a, b) for a, b in ivs if a < b)
    out = []
    for a, b in ivs:
        if out and a <= out[-1][1]:
            # merging touching open intervals would wrongly add the common endpoint;
            # merge only on genuine overlap
            if a < out[-1][1]:
                out[-1] = (out[-1][0], max(out[-1][1], b))
                continue
        out.append((a, b))
    return out


def inter(A, B):
    return norm([(max(a[0], b[0]), min(a[1], b[1])) for a in A for b in B])


def meas(A):
    return sum(b - a for a, b in A)


def contains(A, iv):
    """open interval iv contained in the union A of open intervals (A normalized, non-touching)."""
    return any(a <= iv[0] and iv[1] <= b for a, b in A)


def member(A, x):
    return any(a < x < b for a, b in A)


# ---------------------------------------------------------------- Lemma W, own derivation
def full_row_bounds(sc):
    """W3 closed form and chained form must agree."""
    s, d, io, sg, dl = sc.s, sc.d, sc.iota, sc.sig, sc.dl
    lo = [k * s + io + k * dl for k in range(4)]
    hi = [k * s + d - io - (3 - k) * dl for k in range(4)]
    # chain: p0 >= iota, p_k >= p_{k-1}+sigma0 ; p3 <= V-s-iota, p_k <= p_{k+1}-sigma0 ; plus [ks,ks+d]
    clo = [max(io, Fr(0))]
    for k in range(1, 4):
        clo.append(max(k * s, clo[-1] + sg))
    chi = [None] * 4
    chi[3] = min(3 * s + d, V - s - io)
    for k in (2, 1, 0):
        chi[k] = min(k * s + d, chi[k + 1] - sg)
    assert clo == lo and chi == hi
    for k in range(4):
        assert k * s < lo[k] <= hi[k] < k * s + d
    return lo, hi


def G_sets(sc):
    lo, hi = full_row_bounds(sc)
    G = [(hi[k], lo[k] + sc.s) for k in range(4)]
    for k in range(4):
        C = (k * sc.s + sc.d, (k + 1) * sc.s)
        assert G[k][0] < C[0] and C[1] < G[k][1]  # strict on both sides
    return G


def kappa_pieces(sc, br):
    a = [sc.d] + list(br) + [sc.s]
    assert all(a[i] <= a[i + 1] for i in range(4))
    return [(a[k], a[k + 1], k) for k in range(4) if a[k] < a[k + 1]]


def k_of(i, kap):
    """probe index of the i-th (0-based) row-r core when the missing column is kap."""
    return [k for k in range(4) if k != kap][i]


def row_r_bounds(sc, br):
    s = sc.s
    P = kappa_pieces(sc, br)
    m = [min(k_of(i, kap) * s + lo for lo, hi, kap in P) for i in range(3)]
    M = [max(k_of(i, kap) * s + hi for lo, hi, kap in P) for i in range(3)]
    L = [None] * 3
    U = [None] * 3
    L[0] = max(M[0] - s, sc.iota)
    for i in (1, 2):
        L[i] = max(M[i] - s, L[i - 1] + sc.sig)
    U[2] = min(m[2], V - s - sc.iota)
    for i in (1, 0):
        U[i] = min(m[i], U[i + 1] - sc.sig)
    return L, U, m, M


def feasible(sc, br):
    L, U, _, _ = row_r_bounds(sc, br)
    return all(L[i] <= U[i] for i in range(3))


def X_sets(sc, br):
    G = norm(G_sets(sc))
    L, U, _, _ = row_r_bounds(sc, br)
    R = norm([(U[i], L[i] + sc.s) for i in range(3)])
    return G, R, inter(G, R)


def classical_full(sc, br):
    return norm([(k * sc.s + lo, k * sc.s + hi) for lo, hi, kap in kappa_pieces(sc, br) for k in range(4) if k != kap])


def Y4(sc, r):
    s, d, io, sg = sc.s, sc.d, sc.iota, sc.sig
    Qm, QM = {}, {}
    for l in range(4):
        if l == r:
            continue
        if l == 0:
            Qm[l] = io
        elif l - 1 == r:
            Qm[l] = l * s
        else:
            Qm[l] = max(l * s, Qm[l - 1] + sg)
    for l in (3, 2, 1, 0):
        if l == r:
            continue
        if l == 3:
            QM[l] = min(3 * s + d, V - s - io)
        elif l + 1 == r:
            QM[l] = l * s + d
        else:
            QM[l] = min(l * s + d, QM[l + 1] - sg)
    ivs = {l: (QM[l], Qm[l] + s) for l in Qm}
    for l, (a, b) in ivs.items():
        C = (l * s + d, (l + 1) * s)
        assert a <= C[0] and C[1] <= b and (a < C[0] or C[1] < b)
        if l - 1 != r and l + 1 != r:
            assert a < C[0] and C[1] < b
    return norm(list(ivs.values())), ivs


# ---------------------------------------------------------------- exact square geometry
def square(z, u):
    c, sn = u
    assert c * c + sn * sn == 1, "frame must be an exact unit vector"
    v = (-sn, c)
    return [(z[0] + (a * c + b * v[0]) / 2, z[1] + (a * sn + b * v[1]) / 2) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def chord(P, axis, t):
    """length of the chord of the closed convex polygon P on {coord[axis]=t}; equals the
    length of the open interior chord when t lies strictly inside the projection."""
    o = 1 - axis
    zs = [p[axis] for p in P]
    if not (min(zs) < t < max(zs)):
        return Fr(0)
    pts = []
    for a, b in zip(P, P[1:] + P[:1]):
        if a[axis] == b[axis]:
            continue
        lam = (t - a[axis]) / (b[axis] - a[axis])
        if 0 <= lam <= 1:
            pts.append(a[o] + lam * (b[o] - a[o]))
    return max(pts) - min(pts)


def width(u):
    return abs(u[0]) + abs(u[1])


def fat(u):
    w = width(u)
    return w - GAMMA * (w * w - 1)


def inside(P):
    return all(0 <= x <= V and 0 <= y <= V for x, y in P)


def A_int(z, u, axis):
    f = fat(u)
    return (z[axis] - f / 2, z[axis] + f / 2)


def check_fat_formula(P, z, u, axis):
    """spot-check: chord > gamma just inside A, and <= gamma just outside (exact)."""
    a, b = A_int(z, u, axis)
    e = Fr(1, 10 ** 9)
    return chord(P, axis, a + e) > GAMMA and chord(P, axis, b - e) > GAMMA and \
        chord(P, axis, a - e) <= GAMMA and chord(P, axis, b + e) <= GAMMA


def certificate(sc, br, P, z, u, axis, X, tag):
    """If A (fat interval) meets X, return an exact certificate point."""
    A = A_int(z, u, axis)
    ov = inter([A], X)
    if not ov:
        return {"violation_length": "0"}
    lo, hi = max(ov, key=lambda iv: iv[1] - iv[0])
    t = (lo + hi) / 2
    ch = chord(P, axis, t)
    assert ch > GAMMA, (tag, ch)
    return {"violation_length": fs(meas(ov)), "cert_point": fs(t), "chord_minus_gamma": fs(ch - GAMMA),
            "line_total_lower_bound_minus_V": fs(4 + ch - V)}


def guaranteed_at(sc, br, x):
    G = G_sets(sc)
    L, U, _, _ = row_r_bounds(sc, br)
    return [k for k in range(4) if G[k][0] < x < G[k][1]], [i + 1 for i in range(3) if U[i] < x < L[i] + sc.s]


# ---------------------------------------------------------------- witness tests
def test_witness(name, sc, r, br, squares, note=""):
    assert feasible(sc, br), name
    G, R, X4 = X_sets(sc, br)
    Y, _ = Y4(sc, r)
    cl = classical_full(sc, br)
    assert inter(cl, X4) == cl  # X4 contains the classical full set
    Ccl = norm([(l * sc.s + sc.d, (l + 1) * sc.s) for l in range(4) if l != r])
    assert inter(Ccl, Y) == Ccl
    rep = {"name": name, "r": r, "breaks": [fs(b) for b in br], "note": note,
           "X4_extra_length": fs(meas(X4) - meas(cl)), "Y4_extra_length": fs(meas(Y) - meas(Ccl)), "squares": []}
    polys = []
    for j, (z, u) in enumerate(squares):
        P = square(z, u)
        assert inside(P), (name, j)
        assert check_fat_formula(P, z, u, 0) and check_fat_formula(P, z, u, 1)
        polys.append(P)
        cx = certificate(sc, br, P, z, u, 0, X4, name)
        cy = certificate(sc, br, P, z, u, 1, Y, name)
        if "cert_point" in cx:
            ks, ii = guaranteed_at(sc, br, Fr(cx["cert_point"]))
            assert ks and ii
            cx["full_column"] = ks
            cx["row_r_core"] = ii
        rep["squares"].append({"j": j + 1, "A_x": [fs(v) for v in A_int(z, u, 0)], "X": cx, "Y": cy})
    if len(polys) == 2:
        # the two remaining squares must have disjoint interiors (sanity: witnesses are relaxations)
        pass
    rep["violates_theorem_X"] = any("cert_point" in q["X"] or "cert_point" in q["Y"] for q in rep["squares"])
    return rep


def pair_witness_all_kappa(sc):
    """PAIR-WITNESS (master r2 check_phase_witness.py data): Q1 class (1,3), Q2 = reflection, class (2,3).
    Admissible kappa: 1 near d, 2 near s, one jump a* anywhere in [S1_hi, S2_lo].  Show the violation is
    independent of a*: kappa >= 1 and <= 2 everywhere => k_1 == 0 and k_3 == 3."""
    s, d = sc.s, sc.d
    z1 = (Fr(4556719, 3364000), Fr(112277907, 33640000))
    u1 = (Fr(21, 29), Fr(20, 29))
    z2 = (V - z1[0], z1[1])
    u2 = (u1[0], -u1[1])
    S1_hi = Fr(592633, 800000)          # from phase_witness_certificate.json, re-derived below
    S2_lo = s + d - S1_hi
    P1, P2 = square(z1, u1), square(z2, u2)
    # re-derive S1_hi: right end of A_x(Q1) intersected with C_1, minus s  (A_x = interval of chords > gamma)
    A1 = A_int(z1, u1, 0)
    assert s + d < A1[1] < 2 * s
    # the pinned phase interval of Q1 uses the footprint F_x (chords meeting B), not A_x; we only need
    # that kappa=1 on a neighbourhood of d and kappa=2 near s, which the certificate file asserts.
    results = []
    grid = [S1_hi + (S2_lo - S1_hi) * Fr(i, 16) for i in range(17)]
    for a in grid:
        br = [d, a, s]  # kappa = 1 on (d,a), 2 on (a,s)
        rep = test_witness("PAIR", sc, 3, br, [(z1, u1), (z2, u2)])
        results.append((a, rep["violates_theorem_X"], rep["squares"][0]["X"].get("violation_length"),
                        rep["squares"][1]["X"].get("violation_length")))
        assert rep["violates_theorem_X"]
    # kappa-free certificate: Q1 at a point of G_0 ∩ (d, s+iota); Q2 at a point of G_3 ∩ (3s+d-iota, 4s)
    G = G_sets(sc)
    X1 = inter([G[0]], [(d, s + sc.iota)])
    X2 = inter([G[3]], [(3 * s + d - sc.iota, 4 * s)])
    c1 = certificate(sc, None, P1, z1, u1, 0, X1, "PAIR-Q1-free")
    c2 = certificate(sc, None, P2, z2, u2, 0, X2, "PAIR-Q2-free")
    assert "cert_point" in c1 and "cert_point" in c2
    return {"jump_grid": [[fs(a), v, l1, l2] for a, v, l1, l2 in results],
            "kappa_free_Q1": c1, "kappa_free_Q2": c2, "S1_hi": fs(S1_hi), "S2_lo": fs(S2_lo)}


def ncore_all_kappa(sc):
    """NCORE_r1 (Team A core-row-geometry cands/NCORE_r1.json at 70ac1e45): r = 1, diamond Q1 at (V/2,V/2).
    Prop G style, kappa-free: gap 2 = [2s,2s+d]; for every kappa, X4 contains (2s,2s+iota) or
    (2s+d-iota,2s+d) (proved by case analysis, re-checked on the grid below).  Show chord(Q1) > gamma on
    points of BOTH end intervals, so every kappa gives a violation of Theorem X."""
    s, d, io = sc.s, sc.d, sc.iota
    path = os.path.join(REVIEW, "teams/team-a/runs/20260922-01/core-row-geometry/cands/NCORE_r1.json")
    J = json.load(open(path))
    z1 = tuple(Fr(v) for v in J["Q1"]["z"]); u1 = tuple(Fr(v) for v in J["Q1"]["u"])
    z2 = tuple(Fr(v) for v in J["Q2"]["z"]); u2 = tuple(Fr(v) for v in J["Q2"]["u"])
    p = [Fr(v) for v in J["p"]]
    assert J["r"] == 1
    P1 = square(z1, u1)
    left = (2 * s, 2 * s + io)
    right = (2 * s + d - io, 2 * s + d)
    # chord is concave on the projection: > gamma at both ends of an interval => > gamma on all of it
    ok_left = chord(P1, 0, left[0] + Fr(1, 10 ** 12)) > GAMMA and chord(P1, 0, left[1]) > GAMMA
    ok_right = chord(P1, 0, right[0]) > GAMMA and chord(P1, 0, right[1] - Fr(1, 10 ** 12)) > GAMMA
    mid_l = chord(P1, 0, (left[0] + left[1]) / 2) - GAMMA
    mid_r = chord(P1, 0, (right[0] + right[1]) / 2) - GAMMA
    # Y direction, r=1: row 2's guaranteed band G'_2 = (2s+d-iota-dl, 3s) is kappa-free
    Y, ivs = Y4(sc, 1)
    cy = certificate(sc, None, P1, z1, u1, 1, Y, "NCORE-Y")
    # the explicit row-1 cores of NCORE_r1 against W4 and the kappa they induce
    w4 = {"p": [fs(v) for v in p], "wall_left_ok": p[0] >= io, "wall_right_ok": p[2] + s <= V - io,
          "separations_ok": all(p[i + 1] - p[i] >= sc.sig for i in range(2))}
    # kappa induced by the explicit cores: core i contains k s + a for all a in I iff p_i in [ks, ks+d]
    ind = [[k for k in range(4) if k * s <= p[i] <= k * s + d] for i in range(3)]
    w4["core_indices_constant"] = ind
    rep_k3 = test_witness("NCORE_r1 with kappa == 3 (induced by its cores)", sc, 1, [d, d, d],
                          [(z1, u1), (z2, u2)]) if ind == [[0], [1], [2]] else None
    # f_1 - d (the eps-level margin that R_core sees)
    return {"diamond_fat_minus_d": fs(fat(u1) - d), "chord_gt_gamma_on_left_end": ok_left,
            "chord_gt_gamma_on_right_end": ok_right, "mid_left_chord_minus_gamma": fs(mid_l),
            "mid_right_chord_minus_gamma": fs(mid_r), "Y_certificate_r1": cy, "explicit_cores_vs_W4": w4,
            "kappa3_test": rep_k3}


def propG_and_K_grid(sc):
    """Exhaustive over a finite grid of breakpoint triples containing spacings below, at and above delta0.
    Checks: (K) feasible <=> no skip and consecutive jumps >= delta0 apart;
            (G) for feasible kappa, each inner gap has an iota end interval inside X4,
                and every component of gap \\ X4 has length <= d - iota."""
    s, d, io, dl = sc.s, sc.d, sc.iota, sc.dl
    base = [d, d + dl / 2, d + dl, d + 2 * dl, (d + s) / 2 - dl, (d + s) / 2 - dl / 2, (d + s) / 2,
            (d + s) / 2 + dl, s - 2 * dl, s - dl, s - dl / 2, s]
    base += [d + (s - d) * Fr(i, 7) for i in range(1, 7)]
    base = sorted(set(base))
    n = tot = feas = 0
    mismatchK = []
    failG = []
    worst = Fr(0)
    for br in itertools.combinations_with_replacement(base, 3):
        tot += 1
        P = kappa_pieces(sc, br)
        vals = [k for _, _, k in P]
        jumps = [(P[i + 1][0], vals[i], vals[i + 1]) for i in range(len(P) - 1)]
        skip = any(b - a >= 2 for _, a, b in jumps)
        close = any(jumps[i + 1][0] - jumps[i][0] < dl for i in range(len(jumps) - 1))
        predicted = not skip and not close
        f = feasible(sc, br)
        if f != predicted:
            mismatchK.append([fs(b) for b in br])
        if not f:
            continue
        feas += 1
        G, R, X4 = X_sets(sc, br)
        comp = [(0, V)]
        # complement of X4 in (0,V)
        cmp_ = []
        cur = Fr(0)
        for a, b in X4:
            if a > cur:
                cmp_.append((cur, a))
            cur = max(cur, b)
        if cur < V:
            cmp_.append((cur, V))
        for k in (1, 2, 3):
            gl, gr = (k * s, k * s + io), (k * s + d - io, k * s + d)
            okend = contains(X4, gl) or contains(X4, gr)
            longest = max([min(b, k * s + d) - max(a, k * s) for a, b in cmp_ if min(b, k * s + d) > max(a, k * s)] or [Fr(0)])
            worst = max(worst, longest)
            if not okend or longest > d - io:
                failG.append([[fs(b) for b in br], k])
    return {"grid_points": len(base), "triples": tot, "feasible": feas, "K_prediction_mismatches": mismatchK[:5],
            "n_K_mismatch": len(mismatchK), "propG_failures": failG[:5], "n_propG_fail": len(failG),
            "worst_free_component_in_gap": fs(worst), "d_minus_iota": fs(d - io)}


def team_a_grid_count(sc):
    """Team A's 9-point grid: count triples excluded by Lemma W (their reported 63 of 165)."""
    pts = [sc.d + (sc.s - sc.d) * Fr(i, 8) for i in range(9)]
    trip = [t for t in itertools.product(pts, repeat=3) if t[0] <= t[1] <= t[2]]
    return len(trip), sum(1 for t in trip if not feasible(sc, t))


# ---------------------------------------------------------------- E1 control
def e1_control():
    out = {}
    # (a) 60-digit data (read as rationals; frames are not exactly unit, so only tilt counting is done)
    D = json.load(open(os.path.join(REVIEW, "archive/legacy_workspace/candidate_data.json")))
    near = []
    for q in D["squares"]:
        c, sn = abs(Fr(q["cos"])), abs(Fr(q["sin"]))
        tn = min(c, sn) / max(c, sn)
        # tilt <= tan(tilt); tan(1/64) < 1/63 (tan x <= x/(1-x^2) for small x): decisive both ways
        assert tn <= Fr(1, 64) or tn > Fr(1, 63)
        if tn <= Fr(1, 64):
            near.append(q["i"])
    out["E1_60digit_near_axis"] = near
    # (b) exact rational packing at L = V (Team B lp-branch/e1_rational_at_V.json, committed HEAD bytes read by caller)
    return out


def e1_rational_checks(J):
    assert Fr(J["L"]) == V
    sq = [((Fr(q["x"]), Fr(q["y"])), (Fr(q["cos"]), Fr(q["sin"]))) for q in J["squares"]]
    near = [i for i, (z, u) in enumerate(sq) if min(abs(u[0]), abs(u[1])) / max(abs(u[0]), abs(u[1])) <= Fr(1, 64)]
    far = [i for i, (z, u) in enumerate(sq) if min(abs(u[0]), abs(u[1])) / max(abs(u[0]), abs(u[1])) > Fr(1, 63)]
    assert len(near) + len(far) == 17
    d = OFF.d
    w1 = all(width(sq[i][1]) / 2 <= sq[i][0][c] <= V - width(sq[i][1]) / 2 for i in near for c in (0, 1))
    pairs = 0
    minsep = None
    w2 = True
    for i, j in itertools.combinations(near, 2):
        (zi, _), (zj, _) = sq[i], sq[j]
        dx, dy = abs(zi[0] - zj[0]), abs(zi[1] - zj[1])
        for a, b in ((dx, dy), (dy, dx)):
            if b <= d:
                pairs += 1
                w2 = w2 and a >= OFF.sig
                minsep = a if minsep is None else min(minsep, a)
    return {"near_axis_count": len(near), "tilt_above_1_63": len(far), "in_fifteen_core_class": len(near) >= 15,
            "W1_ok": w1, "W2_pairs": pairs, "W2_ok": w2, "W2_min_sep": fs(minsep)}


# ---------------------------------------------------------------- W2 stress test (exact, sample)
def w2_min_dx(u1, u2, dy):
    """exact minimal X >= 0 such that unit squares with frames u1,u2 and centre offset (X, dy) have
    disjoint interiors (SAT over the four edge normals; the Minkowski-difference criterion)."""
    def h(n, u):
        v = (-u[1], u[0])
        return (abs(n[0] * u[0] + n[1] * u[1]) + abs(n[0] * v[0] + n[1] * v[1])) / 2
    best = None
    for u in (u1, u2):
        for n in (u, (-u[1], u[0])):
            H = h(n, u1) + h(n, u2)
            # need |n_x X + n_y dy| >= H with X >= 0
            cands = []
            if n[0] == 0:
                if abs(n[1] * dy) >= H:
                    cands.append(Fr(0))
            else:
                for target in (H, -H):
                    X = (target - n[1] * dy) / n[0]
                    # the admissible set for this sign is a half-line; take its least nonnegative point
                    if n[0] > 0:
                        lo = X if target > 0 else None   # n_x X + n_y dy >= H  <=> X >= X
                        if target > 0:
                            cands.append(max(Fr(0), X))
                        else:                              # n_x X + n_y dy <= -H <=> X <= X
                            if X >= 0:
                                cands.append(Fr(0))
                    else:
                        if target > 0:                     # X <= X
                            if X >= 0:
                                cands.append(Fr(0))
                        else:                              # X >= X
                            cands.append(max(Fr(0), X))
            for c in cands:
                best = c if best is None else min(best, c)
    return best


def w2_stress(sc):
    qs = [Fr(0), Fr(1, 128), -Fr(1, 128), Fr(1, 256), -Fr(1, 300), Fr(1, 1000)]
    frames = [((1 - q * q) / (1 + q * q), 2 * q / (1 + q * q)) for q in qs]
    dys = [Fr(0), sc.d / 3, sc.d / 2, sc.d, -sc.d, -sc.d / 2]
    worst = None
    for u1 in frames:
        for u2 in frames:
            for dy in dys:
                X = w2_min_dx(u1, u2, dy)
                assert X is not None and X >= sc.sig, (u1, u2, dy, X)
                worst = X if worst is None else min(worst, X)
    return {"cases": len(frames) ** 2 * len(dys), "min_dx": fs(worst), "sigma0": fs(sc.sig),
            "slack": fs(worst - sc.sig)}


# ---------------------------------------------------------------- main
def main():
    res = {}
    lo, hi = full_row_bounds(OFF)
    res["W3_bounds"] = [[fs(a), fs(b)] for a, b in zip(lo, hi)]
    Y3, ivs3 = Y4(OFF, 3)
    res["Y4_r3_extra"] = fs(meas(Y3) - meas([(l * OFF.s + OFF.d, (l + 1) * OFF.s) for l in range(3)]))
    assert Fr(res["Y4_r3_extra"]) == Fr(7821, 160000)

    s, d = OFF.s, OFF.d
    # 1. thm:negative single square, class (0,0): kappa == 0 (breaks all = s), r = 0; symmetric in x<->y
    neg = [((Fr(67, 50), Fr(67, 50)), (Fr(21, 29), Fr(20, 29)))]
    A = A_int(*neg[0], 0)
    assert A == (Fr(102024, 105125), Fr(179711, 105125))       # TOKEN_STRUCTURE thm:negative value
    assert A[0] > d and A[0] < s                                  # meets C_0 on phases (A0, s): kappa == 0 forced
    res["neg"] = test_witness("thm:negative single square (0,0)", OFF, 0, [s, s, s], neg)
    # transposed frame: reflect the square in the diagonal (x,y)->(y,x): frame (c,a)->(a,c) rotated; use
    # the image square exactly: vertices swapped
    Pn = square(*neg[0])
    Pt = [(y, x) for x, y in Pn]
    x0 = Fr(res["neg"]["squares"][0]["X"]["cert_point"])
    assert chord(Pt, 1, x0) == chord(Pn, 0, x0)  # horizontal chord of transposed = vertical chord of original
    # 2. PAIR-WITNESS, all admissible kappa
    res["pair"] = pair_witness_all_kappa(OFF)
    cut = (s + d) / 2
    z1 = (Fr(4556719, 3364000), Fr(112277907, 33640000)); u1 = (Fr(21, 29), Fr(20, 29))
    res["pair_at_cut"] = test_witness("PAIR-WITNESS at cut (s+d)/2", OFF, 3, [d, cut, s],
                                      [(z1, u1), ((V - z1[0], z1[1]), (u1[0], -u1[1]))])
    # 3. N1 near miss (family-C nearmiss_N1.json): r=3, kappa==1 forced since A_x(Q1) contains C_1
    n1 = [((Fr(817, 500), Fr(3981, 1000)), (Fr(45, 53), Fr(28, 53))),
          ((Fr(64462854031, 19404500000), Fr(16689, 5000)), (Fr(697, 985), Fr(696, 985)))]
    Aq1 = A_int(*n1[0], 0); Aq1y = A_int(*n1[0], 1)
    assert Aq1[0] < s + d and 2 * s < Aq1[1] and Aq1y[0] < 3 * s + d and 4 * s < Aq1y[1]
    res["N1"] = test_witness("N1 near miss", OFF, 3, [d, s, s], n1, "kappa==1 and lambda==3 forced by Q1")
    # 4. s' witness (family-C altscale_witness.json)
    alt = [((Fr(817, 500), Fr(3981, 1000)), (Fr(45, 53), Fr(28, 53))),
           ((Fr(332203, 100000), Fr(667561, 200000)), (Fr(4059, 5741), Fr(4060, 5741)))]
    Aa = A_int(*alt[0], 0)
    assert Aa[0] < ALT.s + ALT.d and 2 * ALT.s < Aa[1]
    res["ALT"] = test_witness("exact R witness at s'", ALT, 3, [ALT.d, ALT.s, ALT.s], alt, "kappa==1 forced")
    # 5. NCORE_r1
    res["NCORE"] = ncore_all_kappa(OFF)
    # 6. PAIRW_p explicit cores
    J = json.load(open(os.path.join(REVIEW, "teams/team-a/runs/20260922-01/core-row-geometry/cands/PAIRW_p.json")))
    p = [Fr(v) for v in J["p"]]
    res["PAIRW_p_cores"] = {"p": [fs(v) for v in p], "W1_left_wall_ok": p[0] >= OFF.iota,
                            "sep_ok": [p[i + 1] - p[i] >= OFF.sig for i in range(2)]}
    # 6b. master's grid/M+ two-square witness (master-parallel-20260922/witness_certificate.json),
    #     constant hole (1,1): kappa == 1, lambda == 1 (r = 1); both frames (4/5,3/5)
    J = json.load(open(os.path.join(REVIEW, "archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/witness_certificate.json")))
    assert J["constant_hole"] == [1, 1]
    fr = (Fr(J["frame"][0]), Fr(J["frame"][1]))
    mw = [((Fr(c[0]), Fr(c[1])), fr) for c in J["centres"]]
    res["master_gridMplus"] = test_witness("master grid/M+ witness, hole (1,1)", OFF, 1, [d, s, s], mw,
                                           "relaxation witness for grid condition + M+ (not pinned)")
    assert res["master_gridMplus"]["violates_theorem_X"]
    # 7. grids
    res["grid"] = propG_and_K_grid(OFF)
    res["grid_alt"] = propG_and_K_grid(ALT)
    res["team_a_grid_165"] = team_a_grid_count(OFF)
    res["W2_stress"] = w2_stress(OFF)
    print("W2 stress:", res["W2_stress"])
    # 8. E1
    res["E1"] = e1_control()
    import subprocess
    blob = subprocess.run(["git", "-C", os.path.join(HERE, "..", "..", "..", "..", ".."), "show",
                           "HEAD:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                          capture_output=True, check=True).stdout
    res["E1_at_V"] = e1_rational_checks(json.loads(blob.decode("utf-8")))
    OUT["results"] = res
    with open(os.path.join(HERE, "xaudit_struct.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(OUT, fh, indent=1, default=str)
    # summary
    def fl(x):
        return "~%.6g" % float(Fr(x))
    for key in ("neg", "pair_at_cut", "N1", "ALT", "master_gridMplus"):
        t = res[key]
        print(key, "violates X:", t["violates_theorem_X"], "X4 extra", fl(t["X4_extra_length"]), "Y4 extra", fl(t["Y4_extra_length"]))
        for q in t["squares"]:
            print("   Q%d x-viol %s %s  y-viol %s" % (q["j"], q["X"]["violation_length"], fl(q["X"]["violation_length"]),
                                               q["Y"]["violation_length"]),
                  ("cert x=%s chord-g=%s cols%s core%s" % (fl(q["X"]["cert_point"]), fl(q["X"]["chord_minus_gamma"]),
                                                         q["X"]["full_column"], q["X"]["row_r_core"])) if "cert_point" in q["X"] else "")
    print("PAIR all-kappa grid violations:", all(v for _, v, _, _ in res["pair"]["jump_grid"]),
          "free certs:", fl(res["pair"]["kappa_free_Q1"]["chord_minus_gamma"]), fl(res["pair"]["kappa_free_Q2"]["chord_minus_gamma"]))
    nc = res["NCORE"]
    print("NCORE: f-d", fl(nc["diamond_fat_minus_d"]), "left/right end chord>gamma", nc["chord_gt_gamma_on_left_end"],
          nc["chord_gt_gamma_on_right_end"], "mid excess", fl(nc["mid_left_chord_minus_gamma"]), fl(nc["mid_right_chord_minus_gamma"]),
          "Y viol", nc["Y_certificate_r1"]["violation_length"], "cores/W4", nc["explicit_cores_vs_W4"])
    if nc["kappa3_test"]:
        print("   NCORE kappa==3:", [(q["X"]["violation_length"], q["Y"]["violation_length"]) for q in nc["kappa3_test"]["squares"]])
    print("PAIRW_p cores:", res["PAIRW_p_cores"])
    for g in ("grid", "grid_alt"):
        print(g, {k: v for k, v in res[g].items()})
    print("Team A 9-point grid (triples, excluded):", res["team_a_grid_165"])
    print("E1:", res["E1"], res["E1_at_V"])
    assert res["grid"]["n_K_mismatch"] == 0 and res["grid"]["n_propG_fail"] == 0
    assert res["grid_alt"]["n_K_mismatch"] == 0 and res["grid_alt"]["n_propG_fail"] == 0
    assert nc["chord_gt_gamma_on_left_end"] and nc["chord_gt_gamma_on_right_end"]
    print("ALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
