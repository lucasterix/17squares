"""xa_math.py -- auditor's exact checks of the analytic / structural statements of
c14-struct-decide (TEAM-A-R03-C14X-W14 and the inputs of CONST / MOVE).
Own code (xa_lib); the producer's JSON files are read as DATA only for comparison.

Prints XA_MATH PASS and writes xa_math.json.
"""
import json
import os
import random
import subprocess
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X   # noqa: E402

V, S, D, GAM, IOTA, SIG0 = X.V, X.S, X.D, X.GAM, X.IOTA, X.SIG0
DEL0 = SIG0 - S
PRODDIR = os.path.normpath(os.path.join(HERE, "..", "c14-struct-decide"))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
OUT = {}
FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)


# ------------------------------------------------------------ 1. constants
def constants():
    t = Fr(1, 64)
    # ell(t) = cos t + sin t - sin 2t ; cos t >= 1 - t^2/2 ; sin t >= t - t^3/6 ; sin 2t <= 2t
    ell_lo = 1 - t * t / 2 + t - t ** 3 / 6 - 2 * t
    check(ell_lo > S, "ell(1/64) > s")
    # eps = sqrt2 - gamma - d >= 339/25000000  <=>  (gamma + d + 339/25e6)^2 <= 2
    e = Fr(339, 25000000)
    check((GAM + D + e) ** 2 <= 2, "eps >= 339/25000000")
    check((GAM + D + Fr(340, 25000000)) ** 2 > 2, "eps < 340/25000000 (sharpness of the quoted bound)")
    check(SIG0 > S and DEL0 == Fr(1347, 320000), "delta0")
    check(64 * (1 - D) > V - 1, "W2 case (a) contradiction 64(1-d) > V-1")
    # every tilt > 1/64 has m = tan(t/2) > 1/128 ; m(pi/4) = sqrt2-1 < MMAX
    check(X.MMAX ** 2 + 2 * X.MMAX - 1 > 0, "MMAX > sqrt2 - 1")
    # gamma * max(a,c) < 1 so the poke depth gamma*a*c < min(a,c)
    check(GAM < 1, "gamma < 1")
    OUT["constants"] = {"ell_lo_minus_s": str(ell_lo - S), "ell_lo_minus_s_float": float(ell_lo - S),
                        "eps_lower": "339/25000000"}


# ------------------------------------------------------------ 2. W14 closed forms, X4, G2, typing, B3
def w14_structures():
    orbs = X.hole_orbits()
    check(len(orbs) == 21 and sum(z for _, z in orbs) == 120, "21 orbits, 120 pairs")
    prod = json.load(open(os.path.join(PRODDIR, "w14_struct.json")))["structures"]
    res = []
    G2 = (2 * S, 2 * S + D)
    for si, (holes, size) in enumerate(orbs):
        st = X.const_struct(list(holes))
        Plo, Phi, Qlo, Qhi = st.bounds
        occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
        # closed forms (C14X.md s1) for x; rows with 0 or 1 hole
        for idx, (k, l) in enumerate(occ):
            row_holes = [kk for (kk, ll) in holes if ll == l]
            if len(row_holes) == 0:
                check(Plo[idx] == k * S + IOTA + k * DEL0 and Phi[idx] == k * S + D - IOTA - (3 - k) * DEL0,
                      f"full-row closed form {holes} {(k, l)}")
            elif len(row_holes) == 1:
                h = row_holes[0]
                if k < h:
                    ok = Plo[idx] == k * S + IOTA + k * DEL0 and Phi[idx] == k * S + D - (h - 1 - k) * DEL0
                else:
                    ok = Plo[idx] == k * S + (k - h - 1) * DEL0 and Phi[idx] == k * S + D - IOTA - (3 - k) * DEL0
                check(ok, f"one-hole closed form {holes} {(k, l)}")
        # G2 dead component iff K = {0,3} (x), Lambda = {0,3} (y)
        K = sorted(k for k, l in holes)
        L = sorted(l for k, l in holes)
        compsx = X.complement_components(st.X4)
        compsy = X.complement_components(st.Y4)
        g2x = G2 in compsx
        g2y = G2 in compsy
        check(g2x == (K == [0, 3]), f"G2 x iff K={{0,3}} {holes}")
        check(g2y == (L == [0, 3]), f"G2 y iff L={{0,3}} {holes}")
        # non-hole bands inside X4 ; typing asserted inside Struct ; B3 end bounds
        for opens, hb in ((st.X4, set(K)), (st.Y4, set(L))):
            for k in range(4):
                if k not in hb:
                    check(any(a <= k * S + D and (k + 1) * S <= b for a, b in opens), f"full band in X4 {holes} {k}")
        for comps in (st.cx, st.cy):
            for a, b, bands in comps:
                if len(bands) == 2:
                    k = bands[0]
                    check(b <= (k + 2) * S + D and a >= max(Fr(0), (k - 1) * S + D) and bands[1] == k + 1,
                          f"B3 component ends {holes}")
        # dead components shorter than sqrt2-gamma: record the smallest liveness gap
        deadmax = max([b - a for a, b in compsx + compsy if not X.is_live(b - a)] or [Fr(0)])
        # compare with the producer's data table (data only)
        p = prod[si]
        check([list(c) for c in p["holes"]] == [list(c) for c in holes], f"producer order {si}")
        px = [(Fr(a), Fr(b)) for a, b in p["x"]["X4"]]
        py = [(Fr(a), Fr(b)) for a, b in p["y"]["X4"]]
        check(px == st.X4 and py == st.Y4, f"X4/Y4 agree with producer table {holes}")
        # Prop G14 end-cover table and the W14 bounds table (producer data) vs own values
        for ax, opens, (blo, bhi) in (("x", st.X4, (Plo, Phi)), ("y", st.Y4, (Qlo, Qhi))):
            for g in p[ax]["gaps"]:
                k = g["k"]
                a0, b0 = k * S, min(k * S + D, V)
                lc = max([min(b, b0) - a0 for a, b in opens if a <= a0 < b] or [Fr(0)])
                rc = max([b0 - max(a, a0) for a, b in opens if a < b0 <= b] or [Fr(0)])
                check(Fr(g["left_cover"]) == lc and Fr(g["right_cover"]) == rc, f"G14 end covers {holes} {ax} {k}")
            for idx, (k, l) in enumerate(occ):
                bl = p[ax]["bounds"][f"{k}{l}"]
                check((Fr(bl[0]), Fr(bl[1])) == (blo[idx], bhi[idx]), f"W14 bounds table {holes} {ax} {(k, l)}")
        res.append({"si": si, "holes": holes, "size": size, "g2x": g2x, "g2y": g2y,
                    "ncx": len(st.cx), "ncy": len(st.cy), "deadmax": float(deadmax),
                    "cells": sum(3 if len(c[2]) == 2 else 1 for c in st.cx) *
                    sum(3 if len(c[2]) == 2 else 1 for c in st.cy)})
    OUT["structures"] = res
    return res


# ------------------------------------------------------------ 3. Lemma M patterns
def patterns():
    keys = X.moving_patterns()
    n1 = sum(1 for g, h in keys if len(g) == 1)
    n2 = sum(1 for g, h in keys if len(g) == 2)
    check(len(keys) == 190 and n1 == 80 and n2 == 110, f"190 = 80 + 110 patterns ({len(keys)}, {n1}, {n2})")
    plist = json.load(open(os.path.join(PRODDIR, "w14_patterns.json")))
    same = True
    for p, key in zip(plist, keys):
        cells = []
        for t, a, b0, b1 in p["chains"]:
            cells.append(tuple(sorted(((j, a) if t == "H" else (a, j)) for j in range(b0, b1 + 1))))
        pk = (tuple(sorted(cells)), tuple(sorted(tuple(h) for h in p["fixed_holes"])))
        if pk != key:
            same = False
    check(same and len(plist) == len(keys), "producer pattern order = auditor enumeration")
    # every pattern structure builds (bounds feasible, strictly ordered chains, live comps meet bands)
    for key in keys:
        X.pattern_struct(key)
    OUT["patterns"] = {"n": len(keys), "one_chain": n1, "two_chain": n2}


# ------------------------------------------------------------ 4. E1 controls
def tilt_class(c, s_):
    """1 if unsigned tilt <= 1/64, 0 if > 1/64, None if undecided (exact)."""
    c, s_ = abs(c), abs(s_)
    big, small = max(c, s_), min(c, s_)
    r = small / big
    t = Fr(1, 64)
    tan_lo = t + t ** 3 / 3                     # tan t >= t + t^3/3
    tan_hi = t + t ** 3 / 3 + t ** 5            # tan t <= t + t^3/3 + t^5 for t <= 1/2 (generous)
    if r <= tan_lo:
        return 1
    if r > tan_hi:
        return 0
    return None


def e1_controls():
    d = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    cnt = {1: 0, 0: 0, None: 0}
    for sq in d["squares"]:
        cnt[tilt_class(Fr(sq["cos"]), Fr(sq["sin"]))] += 1
    try:
        txt = subprocess.run(["/Library/Developer/CommandLineTools/usr/bin/git", "-C", ROOT, "show",
                              "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                             capture_output=True, text=True, check=True).stdout
        e2 = json.loads(txt)
        cnt2 = {1: 0, 0: 0, None: 0}
        for sq in e2["squares"]:
            cnt2[tilt_class(Fr(sq["cos"]), Fr(sq["sin"]))] += 1
    except Exception as ex:          # noqa: BLE001
        cnt2 = {"error": str(ex)}
    check(cnt[1] == 10 and cnt[0] == 7 and cnt[None] == 0, "E1 at U: 10 near-axis, 7 tilted")
    check(cnt2.get(1) == 10 and cnt2.get(0) == 7, "E1 at V (Team B): 10 near-axis, 7 tilted")
    OUT["E1"] = {"at_U": {"near_axis": cnt[1], "tilted": cnt[0], "undecided": cnt[None]},
                 "at_V_teamB": {"near_axis": cnt2.get(1), "tilted": cnt2.get(0)},
                 "verdict": "outside the class 'exactly three tilts > 1/64' (7 > 3); no claim can exclude E1"}


# ------------------------------------------------------------ 5. exact geometry for row tests
def square_poly(z, m, sg):
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m) * sg
    u = (c, a)
    v = (-a, c)
    return [(z[0] + e1 * u[0] / 2 + e2 * v[0] / 2, z[1] + e1 * u[1] / 2 + e2 * v[1] / 2)
            for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]      # counter-clockwise


def axis_square(cx, cy, side):
    h = side / 2
    return [(cx + h, cy + h), (cx - h, cy + h), (cx - h, cy - h), (cx + h, cy - h)]


def clip(subject, clipper):
    """Sutherland-Hodgman, both convex and counter-clockwise; exact."""
    out = subject
    n = len(clipper)
    for i in range(n):
        A, B = clipper[i], clipper[(i + 1) % n]
        inp, out = out, []
        if not inp:
            break

        def inside(P):
            return (B[0] - A[0]) * (P[1] - A[1]) - (B[1] - A[1]) * (P[0] - A[0]) >= 0

        def inter(P, Q):
            dx, dy = Q[0] - P[0], Q[1] - P[1]
            ex, ey = B[0] - A[0], B[1] - A[1]
            # solve P + t(Q-P) on line AB:  cross(B-A, P + t(Q-P) - A) = 0
            num = ex * (P[1] - A[1]) - ey * (P[0] - A[0])
            t = -num / (ex * dy - ey * dx)
            return (P[0] + t * dx, P[1] + t * dy)
        for j in range(len(inp)):
            P, Q = inp[j], inp[(j + 1) % len(inp)]
            if inside(Q):
                if not inside(P):
                    out.append(inter(P, Q))
                out.append(Q)
            elif inside(P):
                out.append(inter(P, Q))
    return out


def parea(poly):
    if len(poly) < 3:
        return Fr(0)
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly))) / 2


class FakeInst(X.Inst):
    """row generator with a chosen centring point and chosen core box / ends."""

    def __init__(self, T, zeta, cores=None, ends=None, X4=None, Y4=None):
        class St:
            pass
        self.st = St()
        self.st.cores = cores or {}
        self.st.X4 = X4 or []
        self.st.Y4 = Y4 or []
        self.T = T
        self.N = len(T)
        self.zeta = zeta
        self.ends = ends or [(Fr(0), V, Fr(0), V)] * len(T)
        self.cache = {}


def true_row_holds(inst, inst_exact, name, z):
    """the TRUE inequality (true coefficients from the degenerate-box instance) against
    the relaxed right-hand side of the interval instance; also checks that every true
    coefficient lies in its interval."""
    coef, rhi = inst.row(name)
    cex, _ = inst_exact.row(name)
    tot = Fr(0)
    for j, c in cex.items():
        assert c[0] == c[1] and coef[j][0] <= c[0] <= coef[j][1], "true coefficient outside interval"
        tot += c[0] * (z[j] - inst.zeta[j])
    return tot <= rhi


def exact_row_holds(inst_exact, name, z):
    coef, rhi = inst_exact.row(name)
    tot = Fr(0)
    for j, c in coef.items():
        assert c[0] == c[1]
        tot += c[0] * (z[j] - inst_exact.zeta[j])
    return tot <= rhi


def rand_m(rng):
    return Fr(rng.randint(1, 1000), 1000) * (X.MMAX - X.MMIN) + X.MMIN


def row_tests(n_tt=3000, n_tc=3000, n_pk=3000, seed=20260923):
    rng = random.Random(seed)
    stats = {"tt_disjoint": 0, "tt_fail": 0, "tc_disjoint": 0, "tc_fail": 0,
             "pk_trials": 0, "pk_mismatch": 0, "pk_hits": 0, "tt_touching": 0}
    # TT: two T squares; disjoint interiors (clip area 0) => some option holds (exact + interval)
    for _ in range(n_tt):
        m1, m2 = rand_m(rng), rand_m(rng)
        g1, g2 = rng.choice((1, -1)), rng.choice((1, -1))
        z1 = (Fr(2), Fr(2))
        z2 = (Fr(2) + Fr(rng.randint(-1600, 1600), 1000), Fr(2) + Fr(rng.randint(-1600, 1600), 1000))
        P1, P2 = square_poly(z1, m1, g1), square_poly(z2, m2, g2)
        if parea(clip(P1, P2)) != 0:
            continue
        stats["tt_disjoint"] += 1
        # exact instance (degenerate boxes) and an interval instance (random box around m)
        Te = [X.TiltBox(m1, m1, g1), X.TiltBox(m2, m2, g2)]
        lo1 = max(X.MMIN, m1 - Fr(rng.randint(0, 50), 1000)); hi1 = min(X.MMAX, m1 + Fr(rng.randint(0, 50), 1000))
        lo2 = max(X.MMIN, m2 - Fr(rng.randint(0, 50), 1000)); hi2 = min(X.MMAX, m2 + Fr(rng.randint(0, 50), 1000))
        Ti = [X.TiltBox(lo1, hi1, g1), X.TiltBox(lo2, hi2, g2)]
        zeta = [Fr(rng.randint(0, 4000), 1000) for _ in range(4)]
        ie, ii = FakeInst(Te, zeta), FakeInst(Ti, zeta)
        z = [z1[0], z1[1], z2[0], z2[1]]
        names = [f"tt:0:1:{o}{k}{g:+d}" for o in (0, 1) for k in "uv" for g in (1, -1)]
        if not any(exact_row_holds(ie, nm, z) for nm in names) or not all(true_row_holds(ii, ie, nm, z) for nm in names if exact_row_holds(ie, nm, z)):
            stats["tt_fail"] += 1
    # TC: T square vs closed axis-parallel core of side s ; core box around the true centre
    for _ in range(n_tc):
        m = rand_m(rng)
        g = rng.choice((1, -1))
        z = (Fr(2), Fr(2))
        c = (Fr(2) + Fr(rng.randint(-1400, 1400), 1000), Fr(2) + Fr(rng.randint(-1400, 1400), 1000))
        P = square_poly(z, m, g)
        C = axis_square(c[0], c[1], S)
        if parea(clip(P, C)) != 0:
            continue
        stats["tc_disjoint"] += 1
        r = [Fr(rng.randint(0, 30), 1000) for _ in range(4)]
        cores = {"k": (c[0] - r[0], c[0] + r[1], c[1] - r[2], c[1] + r[3])}
        coree = {"k": (c[0], c[0], c[1], c[1])}
        lo = max(X.MMIN, m - Fr(rng.randint(0, 50), 1000)); hi = min(X.MMAX, m + Fr(rng.randint(0, 50), 1000))
        zeta = [Fr(rng.randint(0, 4000), 1000) for _ in range(2)]
        ie = FakeInst([X.TiltBox(m, m, g)], zeta, cores=coree)
        ii = FakeInst([X.TiltBox(lo, hi, g)], zeta, cores=cores)
        names = [f"tc:0:k:{o}" for o in ("xr", "xl", "yu", "yd", "u+", "u-", "v+", "v-")]
        zz = [z[0], z[1]]
        if not any(exact_row_holds(ie, nm, zz) for nm in names) or not all(true_row_holds(ii, ie, nm, zz) for nm in names if exact_row_holds(ie, nm, zz)):
            stats["tc_fail"] += 1
    # POKE: T square with A inside [E, ...] (x - f/2 >= E) poking past E; exact chord at E
    for _ in range(n_pk):
        m = rand_m(rng)
        g = rng.choice((1, -1))
        side = rng.choice("LRBT")
        E = Fr(rng.randint(500, 4000), 1000)
        c_ = (1 - m * m) / (1 + m * m)
        a_ = 2 * m / (1 + m * m)
        w = c_ + a_
        f = w - GAM * (w * w - 1)
        # depth p in (0, (w-f)/2]
        p = (w - f) / 2 * Fr(rng.randint(1, 1000), 1000)
        other = Fr(rng.randint(1000, 3600), 1000)
        if side == "L":
            z = (E - p + w / 2, other)
        elif side == "R":
            z = (E + p - w / 2, other)
        elif side == "B":
            z = (other, E - p + w / 2)
        else:
            z = (other, E + p - w / 2)
        poly = square_poly(z, m, g)
        # exact chord of the open square on the line through E
        vert = side in "LR"
        pts = []
        for i in range(4):
            A, B = poly[i], poly[(i + 1) % 4]
            ka = 0 if vert else 1
            if (A[ka] - E) * (B[ka] - E) <= 0 and A[ka] != B[ka]:
                t = (E - A[ka]) / (B[ka] - A[ka])
                pts.append(A[1 - ka] + t * (B[1 - ka] - A[1 - ka]))
        lo_, hi_ = min(pts), max(pts)
        T = X.TiltBox(m, m, g)
        ends = [(E if side == "L" else Fr(0), E if side == "R" else V, E if side == "B" else Fr(0), E if side == "T" else V)]
        opens = [(E - 1, E)] if side in "LB" else [(E, E + 1)]
        inst = FakeInst([T], [z[0], z[1]], ends=ends, X4=opens if vert else [], Y4=[] if vert else opens)
        for mm in range(5):
            inwin = (Fr(mm) <= lo_) and (hi_ <= Fr(mm) + GAM)
            rows = [f"pk:0:{side}:m{mm}:lo", f"pk:0:{side}:m{mm}:hi"]
            rowok = all(exact_row_holds(inst, nm, [z[0], z[1]]) for nm in rows)
            stats["pk_trials"] += 1
            stats["pk_hits"] += int(inwin)
            if inwin != rowok:
                stats["pk_mismatch"] += 1
    check(stats["tt_fail"] == 0 and stats["tc_fail"] == 0 and stats["pk_mismatch"] == 0, "row tests")
    OUT["row_tests"] = stats


def main():
    constants()
    w14_structures()
    patterns()
    e1_controls()
    row_tests()
    OUT["fails"] = FAILS
    with open(os.path.join(HERE, "xa_math.json"), "w") as fh:
        json.dump(OUT, fh, indent=1, default=str)
    print(json.dumps({k: OUT[k] for k in ("constants", "patterns", "E1", "row_tests")}, default=str))
    print("XA_MATH PASS" if not FAILS else f"XA_MATH FAIL ({len(FAILS)})")


if __name__ == "__main__":
    main()
