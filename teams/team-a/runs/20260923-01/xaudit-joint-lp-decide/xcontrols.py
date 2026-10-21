"""xcontrols.py -- adversary's exact controls for the joint-lp-decide audit (xaudit-joint-lp-decide).

Imports only the adversary's own xv_verify.py (row functions and enclosures) and the standard library.
Nothing from the producer.  All decisions are exact (fractions.Fraction); random numbers only choose
test instances (seeded, deterministic).  Writes xcontrols.json (small).

Parts
 A  Lemmas 2.1/2.2/2.4 on random rational squares, every side and both signs: exact chord at the
    boundary by half-plane intersection (independent of the vertex/normal logic); chord length p/K;
    the poke rows 'lo'/'hi' are equivalent to  M <= y_lo  /  M + gamma >= y_hi  (resp. x for B/T);
    the fat interval {chord > gamma} has end points z +- f/2 (chord exactly gamma there).
 B  separation rows: some of the eight 'sep' rows is <= 0  iff  the exact intersection area is 0
    (Sutherland-Hodgman clipping, exact), including exact boundary contacts.
 C  pokesum: at a shared boundary, chord_1 + chord_2 <= gamma  implies  K2 p1 + K1 p2 <= gamma K1 K2.
 D  genuine R configuration (family C's s' witness at s' = 12303/12500, gap type) satisfies every row
    of its type (the rows do not exclude a true R configuration); PAIR-WITNESS (switch, r = 3) satisfies
    every single-square and separation row and fails exactly pokesum B.
 E  E1: number of squares with unsigned tilt > 1/64 rad (60-digit data read as exact rationals).
 F  RUN01-W-BUG: exact box on which run-01's w_lo = w(m0) exceeds the true minimum w(m1).
Usage: /opt/homebrew/bin/python3 xcontrols.py      (expected last line: ALL CONTROLS PASS)
"""
import os
import sys
import json
import random
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xv_verify as X          # the adversary's own code  # noqa: E402

V, S, D, G = X.V, X.S, X.D, X.G
rng = random.Random(20260923)
res = {}


def frame(m, sg):
    return (X.cm(m), sg * X.am(m))


def chord_v(z, u, x0):
    """exact closed chord {y : (x0, y) in Q} of Q = {|u.(p-z)| <= 1/2, |v.(p-z)| <= 1/2}, or None"""
    c, sn = u
    lo, hi = None, None
    for (px, py) in ((c, sn), (-sn, c)):              # u and v
        # |px (x0 - zx) + py (y - zy)| <= 1/2
        base = px * (x0 - z[0])
        if py == 0:
            if abs(base) > Fr(1, 2):
                return None
            continue
        a1, a2 = (-Fr(1, 2) - base) / py + z[1], (Fr(1, 2) - base) / py + z[1]
        l, h = min(a1, a2), max(a1, a2)
        lo = l if lo is None else max(lo, l)
        hi = h if hi is None else min(hi, h)
    if lo is None or lo > hi:
        return None
    return lo, hi


def chord_h(z, u, y0):
    """exact chord {x : (x, y0) in Q} via the transposed square"""
    c, sn = u
    # transpose (x,y)->(y,x): frame vectors (c, sn)->(sn, c) and (-sn, c)->(c, -sn); both are unit and orthogonal
    zt = (z[1], z[0])
    lo, hi = None, None
    for (px, py) in ((sn, c), (c, -sn)):
        base = px * (y0 - zt[0])
        if py == 0:
            if abs(base) > Fr(1, 2):
                return None
            continue
        a1, a2 = (-Fr(1, 2) - base) / py + zt[1], (Fr(1, 2) - base) / py + zt[1]
        l, h = min(a1, a2), max(a1, a2)
        lo = l if lo is None else max(lo, l)
        hi = h if hi is None else min(hi, h)
    if lo is None or lo > hi:
        return None
    return lo, hi


def pval(iv):
    assert iv[0] == iv[1]
    return iv[0]


def rand_m():
    return Fr(rng.randrange(1, 41421), 100000) if rng.random() < 0.9 else Fr(rng.randrange(41400, 41422), 100000)


# ------------------------------------------------------------------ A
def part_A(n=400):
    bad = []
    checks = 0
    for it in range(n):
        m = rand_m()
        sg = rng.choice((1, -1))
        T = X.Tilt(sg, m, m)
        c, a = X.cm(m), X.am(m)
        u = frame(m, sg)
        w, K, f = c + a, a * c, pval(T.f)
        assert pval(T.w) == w and pval(T.K) == K
        z = (Fr(rng.randrange(150000, 320000), 100000), Fr(rng.randrange(150000, 320000), 100000))
        # Lemma 2.2: fat interval end points
        for sgn in (1, -1):
            e = z[0] + sgn * f / 2
            ch = chord_v(z, u, e)
            checks += 1
            if ch is None or ch[1] - ch[0] != G:
                bad.append(("fat end", str(m), sg))
            tiny = Fr(1, 10 ** 9)
            chin, chout = chord_v(z, u, e - sgn * tiny), chord_v(z, u, e + sgn * tiny)
            if not (chin[1] - chin[0] > G and (chout is None or chout[1] - chout[0] < G)):
                bad.append(("fat strict", str(m), sg))
        # Lemma 2.4 on all four sides
        for side in "LRBT":
            p = Fr(rng.randrange(1, 10 ** 6), 10 ** 6) * G * K
            if side == "L":
                Xb = z[0] - w / 2 + p
                ch = chord_v(z, u, Xb)
            elif side == "R":
                Xb = z[0] + w / 2 - p
                ch = chord_v(z, u, Xb)
            elif side == "B":
                Xb = z[1] - w / 2 + p
                ch = chord_h(z, u, Xb)
            else:
                Xb = z[1] + w / 2 - p
                ch = chord_h(z, u, Xb)
            checks += 1
            if ch is None or ch[1] - ch[0] != p / K:
                bad.append(("chord p/K", side, str(m), sg))
                continue
            n_lo, n_hi = T.poke_normals(side)
            nlo = (pval(n_lo[0]), pval(n_lo[1]))
            nhi = (pval(n_hi[0]), pval(n_hi[1]))
            cands = [ch[0], ch[1] - G, ch[0] - Fr(1, 10 ** 7), ch[0] + Fr(1, 10 ** 7),
                     ch[1] - G - Fr(1, 10 ** 7), ch[1] - G + Fr(1, 10 ** 7)]
            cands += [Fr(rng.randrange(-100000, 500000), 100000) for _ in range(6)]
            for M in cands:
                if side in "LR":
                    Plo, Phi = (Xb, M), (Xb, M + G)
                else:
                    Plo, Phi = (M, Xb), (M + G, Xb)
                glo = Fr(1, 2) - (nlo[0] * (Plo[0] - z[0]) + nlo[1] * (Plo[1] - z[1]))
                ghi = Fr(1, 2) - (nhi[0] * (Phi[0] - z[0]) + nhi[1] * (Phi[1] - z[1]))
                checks += 2
                if (glo <= 0) != (M <= ch[0]):
                    bad.append(("lo row", side, str(m), sg, str(M)))
                if (ghi <= 0) != (M + G >= ch[1]):
                    bad.append(("hi row", side, str(m), sg, str(M)))
    return {"instances": n, "exact_checks": checks, "failures": bad[:5], "nfail": len(bad)}


# ------------------------------------------------------------------ B
def verts(z, u):
    c, sn = u
    out = []
    for e1, e2 in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        out.append((z[0] + (e1 * c - e2 * sn) / 2, z[1] + (e1 * sn + e2 * c) / 2))
    return out


def ccw(P):
    A = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    return P if A > 0 else P[::-1]


def clip_area(P, Qp):
    P, Qp = ccw(P), ccw(Qp)
    out = P
    for i in range(len(Qp)):
        A, B = Qp[i], Qp[(i + 1) % len(Qp)]

        def side(p):
            return (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])
        inp, out = out, []
        if not inp:
            break
        for j in range(len(inp)):
            cur, prv = inp[j], inp[j - 1]
            sc, sp = side(cur), side(prv)
            if sc >= 0:
                if sp < 0:
                    t = sp / (sp - sc)
                    out.append((prv[0] + t * (cur[0] - prv[0]), prv[1] + t * (cur[1] - prv[1])))
                out.append(cur)
            elif sp >= 0:
                t = sp / (sp - sc)
                out.append((prv[0] + t * (cur[0] - prv[0]), prv[1] + t * (cur[1] - prv[1])))
    if len(out) < 3:
        return Fr(0)
    return abs(sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1]
                   for i in range(len(out)))) / 2


def sep_rows_ok(T, z1, z2):
    zc = {"x1": z1[0], "y1": z1[1], "x2": z2[0], "y2": z2[1]}
    vals = []
    for sp in X.SEPS:
        A = X.make_row(sp, "const11", T, zc)
        vals.append(pval(A.E))
    return min(vals) <= 0, min(vals)


def part_B(npairs=500):
    bad, touch, disj, over = [], 0, 0, 0
    for it in range(npairs):
        m1, m2 = rand_m(), rand_m()
        s1, s2 = rng.choice((1, -1)), rng.choice((1, -1))
        T = (X.Tilt(s1, m1, m1), X.Tilt(s2, m2, m2))
        u1, u2 = frame(m1, s1), frame(m2, s2)
        z1 = (Fr(2), Fr(2))
        if it % 3 == 0:
            # exact contact along a random edge normal of one square
            j = rng.choice((0, 1))
            nm = rng.choice(("u", "v"))
            e = rng.choice((1, -1))
            Tj, To = T[j], T[1 - j]
            n = Tj.u if nm == "u" else Tj.v
            n = (pval(n[0]), pval(n[1]))
            uo, vo = (pval(To.u[0]), pval(To.u[1])), (pval(To.v[0]), pval(To.v[1]))
            H = (abs(n[0] * uo[0] + n[1] * uo[1]) + abs(n[0] * vo[0] + n[1] * vo[1])) / 2
            tt = Fr(rng.randrange(-60, 61), 100)
            perp = (-n[1], n[0])
            dist = Fr(1, 2) + H
            dz = (e * dist * n[0] + tt * perp[0], e * dist * n[1] + tt * perp[1])
            z2 = (z1[0] + dz[0], z1[1] + dz[1])
            ok, mn = sep_rows_ok(T, z1, z2)
            area = clip_area(verts(z1, u1), verts(z2, u2))
            touch += 1
            if not ok or area != 0:
                bad.append(("contact", str(m1), s1, str(m2), s2, float(mn), float(area)))
            continue
        z2 = (Fr(2) + Fr(rng.randrange(-150, 151), 100), Fr(2) + Fr(rng.randrange(-150, 151), 100))
        ok, mn = sep_rows_ok(T, z1, z2)
        area = clip_area(verts(z1, u1), verts(z2, u2))
        if area == 0:
            disj += 1
        else:
            over += 1
        if ok != (area == 0):
            bad.append(("sat", str(m1), s1, str(m2), s2, float(mn), float(area)))
    return {"pairs": npairs, "exact_contacts": touch, "disjoint": disj, "overlapping": over,
            "failures": bad[:5], "nfail": len(bad)}


# ------------------------------------------------------------------ C
def part_C(n=600):
    bad, tested, tight = [], 0, 0
    for it in range(n):
        side = rng.choice("LRBT")
        m1, m2 = rand_m(), rand_m()
        s1, s2 = rng.choice((1, -1)), rng.choice((1, -1))
        T = (X.Tilt(s1, m1, m1), X.Tilt(s2, m2, m2))
        us = (frame(m1, s1), frame(m2, s2))
        Xb = Fr(3)
        zs, ls, ps = [], [], []
        for j in (0, 1):
            c, a = X.cm((m1, m2)[j]), X.am((m1, m2)[j])
            w, K = c + a, a * c
            p = Fr(rng.randrange(-300000, 1000001), 10 ** 6) * G * K
            other = Fr(rng.randrange(100000, 400000), 100000)
            coord = {"L": Xb - p + w / 2, "R": Xb + p - w / 2, "B": Xb - p + w / 2, "T": Xb + p - w / 2}[side]
            z = (coord, other) if side in "LR" else (other, coord)
            ch = chord_v(z, us[j], Xb) if side in "LR" else chord_h(z, us[j], Xb)
            ell = Fr(0) if ch is None else ch[1] - ch[0]
            zs.append(z)
            ls.append(ell)
            ps.append(p)
        ax = "x" if side in "LR" else "y"
        zc = {"x1": zs[0][0], "y1": zs[0][1], "x2": zs[1][0], "y2": zs[1][1]}
        # pokesum with boundary B = Xb: evaluate the formula of make_row with a custom geometry
        saved = X.geometry
        X.geometry = lambda cls: [{sd: ("fix", Xb) for sd in "LRBT"}, {sd: ("fix", Xb) for sd in "LRBT"}]
        try:
            g = pval(X.make_row(f"pokesum {side}", "const11", T, zc).E)
        finally:
            X.geometry = saved
        tested += 1
        if ls[0] + ls[1] <= G:
            tight += 1
            if not g <= 0:
                bad.append((side, str(m1), str(m2), float(g)))
        if ps[0] > 0 and ps[1] > 0 and (g <= 0) != (ls[0] + ls[1] <= G):
            bad.append(("equiv", side, float(g)))
    return {"pairs": n, "with_chord_sum_le_gamma": tight, "failures": bad[:5], "nfail": len(bad)}


# ------------------------------------------------------------------ D
def rows_at_point(geo_fn, T, zc, pokesums):
    """exact values of all rows at a point configuration for a custom geometry"""
    saved = X.geometry
    X.geometry = geo_fn
    try:
        out = {}
        for j in (0, 1):
            always, disj = X.square_rows("custom", j)
            vals = {nm: pval(X.make_row(nm, "custom", T, zc).E) for nm in always}
            out[f"Q{j + 1} always"] = vals
            for dn, opts in disj.items():
                ov = []
                for o in opts:
                    ov.append(max(pval(X.make_row(nm, "custom", T, zc).E) for nm in o))
                out[dn] = ov
        out["pokesum"] = {ps: pval(X.make_row(ps, "custom", T, zc).E) for ps in pokesums}
        out["sep"] = min(pval(X.make_row(sp, "custom", T, zc).E) for sp in X.SEPS)
    finally:
        X.geometry = saved
    return out


def m_of_frame(c, sn):
    """m = tan(|t|/2) = |sn| / (1 + c) (exact for rational frames), sigma = sign(sn)"""
    return abs(sn) / (1 + c), (1 if sn >= 0 else -1)


def part_D():
    out = {}
    # (i) family C's exact R witness at s' (gap type), read from the archive (data only)
    wpath = os.path.join(HERE, "..", "..", "..", "..", "..", "archive", "packing17_proof_7pc6f5x7", "responses",
                         "r3_20260922", "family-C", "altscale_witness.json")
    W = json.load(open(wpath))
    sp = Fr(W["scale"]["s_prime"])
    dp = V - 4 * sp
    assert Fr(W["scale"]["d_prime"]) == dp and W["r"] == 3 and W["kappa"] == "constant 1"
    sqs = []
    for key in ("Q1", "Q2"):
        z = tuple(Fr(t) for t in W[key]["z"])
        c, sn = (Fr(t) for t in W[key]["u"])
        assert c * c + sn * sn == 1
        m, sg = m_of_frame(c, sn)
        if m > X.MMAX:           # reduce: frame (c, sn) with |t| > 45 deg -> rotate by 90 deg
            c, sn = abs(sn), (-c if sn > 0 else c)
            m, sg = m_of_frame(c, sn)
        sqs.append((z, m, sg))
    T = tuple(X.Tilt(sg, m, m) for (_, m, sg) in sqs)
    zc = {"x1": sqs[0][0][0], "y1": sqs[0][0][1], "x2": sqs[1][0][0], "y2": sqs[1][0][1]}
    # kappa == 1, r = 3: Q1 in the component [s', 2s'+d'] of column 1; Q2's fat interval in the gap
    # [3s', 3s'+d'] (full column 2 near s' on its left, full column 3 near d' on its right); rows: [3s', V].

    def geo_sprime(cls):
        return [{"L": ("fix", sp), "R": ("fix", 2 * sp + dp), "B": ("fix", 3 * sp), "T": ("wall", V)},
                {"L": ("fix", 3 * sp), "R": ("fix", 3 * sp + dp), "B": ("fix", 3 * sp), "T": ("wall", V)}]
    rw = rows_at_point(geo_sprime, T, zc, ["pokesum B"])
    ok_always = all(v <= 0 for k, d in rw.items() if k.endswith("always") for v in d.values())
    ok_disj = all(min(v) <= 0 for k, v in rw.items() if k.startswith("Q") and not k.endswith("always"))
    ok_ps = all(v <= 0 for v in rw["pokesum"].values())
    ok_sep = rw["sep"] <= 0
    out["s_prime_witness"] = {"always_rows_ok": ok_always, "each_disjunction_has_true_option": ok_disj,
                              "pokesum_ok": ok_ps, "separation_ok": ok_sep,
                              "max_always": float(max(v for k, d in rw.items() if k.endswith("always") for v in d.values())),
                              "pass": ok_always and ok_disj and ok_ps and ok_sep}
    # (ii) PAIR-WITNESS: u=(21/29,20/29), z1 as recorded, Q2 = reflection of Q1 in x = V/2, r = 3,
    #      kappa: breaks (d, (s+d)/2, s)  -> switch type with a = (s+d)/2
    z1 = (Fr(4556719, 3364000), Fr(112277907, 33640000))
    u1 = (Fr(21, 29), Fr(20, 29))
    z2 = (V - z1[0], z1[1])
    u2 = (Fr(21, 29), Fr(-20, 29))
    aa = (S + D) / 2
    sq = []
    for z, (c, sn) in ((z1, u1), (z2, u2)):
        m, sg = m_of_frame(c, sn)
        sq.append((z, m, sg))
    T = tuple(X.Tilt(sg, m, m) for (_, m, sg) in sq)
    zc = {"x1": z1[0], "y1": z1[1], "x2": z2[0], "y2": z2[1], "a": aa}

    def geo_pw(cls):
        return [{"L": ("fix", S), "R": ("var", S), "B": ("fix", 3 * S), "T": ("wall", V)},
                {"L": ("var", 2 * S), "R": ("fix", 3 * S + D), "B": ("fix", 3 * S), "T": ("wall", V)}]
    rw = rows_at_point(geo_pw, T, zc, ["pokesum B"])
    ok_always = all(v <= 0 for k, d in rw.items() if k.endswith("always") for v in d.values())
    ok_disj = all(min(v) <= 0 for k, v in rw.items() if k.startswith("Q") and not k.endswith("always"))
    out["pair_witness"] = {"always_rows_ok": ok_always, "each_disjunction_has_true_option": ok_disj,
                           "separation_ok": rw["sep"] <= 0, "pokesum_B": str(rw["pokesum"]["pokesum B"]),
                           "pokesum_B_fails": rw["pokesum"]["pokesum B"] > 0,
                           "pass": ok_always and ok_disj and rw["sep"] <= 0 and rw["pokesum"]["pokesum B"] > 0}
    return out


# ------------------------------------------------------------------ E
def part_E():
    path = os.path.join(HERE, "..", "..", "..", "..", "..", "archive", "legacy_workspace", "candidate_data.json")
    Dd = json.load(open(path))
    L = Fr(Dd["L"])
    s64_hi = Fr(1, 64)                                    # sin(1/64) < 1/64
    s64_lo = Fr(1, 64) - Fr(1, 6 * 64 ** 3)              # sin x > x - x^3/6
    big, small, amb = 0, 0, 0
    minmargin = None
    for q in Dd["squares"]:
        c, sn = abs(Fr(q["cos"])), abs(Fr(q["sin"]))
        t = min(c, sn)                                    # sin of the reduced unsigned tilt (data precision 1e-59)
        if t > s64_hi + Fr(1, 10 ** 50):
            big += 1
        elif t < s64_lo - Fr(1, 10 ** 50):
            small += 1
        else:
            amb += 1
        mg = min(abs(t - s64_hi), abs(t - s64_lo))
        minmargin = mg if minmargin is None else min(minmargin, mg)
    return {"L": float(L), "L_lt_V": L < V, "tilted_gt_1_64": big, "tilted_le_1_64": small, "ambiguous": amb,
            "min_distance_to_threshold": float(minmargin),
            "pass": big == 7 and small == 10 and amb == 0 and L < V}


# ------------------------------------------------------------------ F
def part_F():
    def w(m):
        return X.cm(m) + X.am(m)
    m0, m1 = Fr(41421, 100000), Fr(41422, 100000)
    crit0, crit1 = m0 * m0 + 2 * m0 - 1, m1 * m1 + 2 * m1 - 1
    ex = w(m0) > w(m1)                       # run-01's w_lo = w(m0) exceeds the minimum w(m1) on [m0, m1]
    m0b = Fr(4, 10)                          # a box with m1 > sqrt2-1 on which w(m0) IS the minimum
    notuniv = w(m0b) < w(m1)
    return {"box": [str(m0), str(m1)], "m0_left_of_max": crit0 < 0, "m1_right_of_max": crit1 > 0,
            "w(m0)-w(m1)": float(w(m0) - w(m1)), "w_lo_not_lower_bound": ex,
            "counter_box_[0.4,MMAX]_w(m0)<w(m1)": notuniv, "pass": ex and crit0 < 0 < crit1}


if __name__ == "__main__":
    res["A_lemmas_2_1_2_2_2_4"] = part_A()
    print("A", res["A_lemmas_2_1_2_2_2_4"], flush=True)
    res["B_separation"] = part_B()
    print("B", res["B_separation"], flush=True)
    res["C_pokesum"] = part_C()
    print("C", res["C_pokesum"], flush=True)
    res["D_witnesses"] = part_D()
    print("D", res["D_witnesses"], flush=True)
    res["E_E1"] = part_E()
    print("E", res["E_E1"], flush=True)
    res["F_run01_w"] = part_F()
    print("F", res["F_run01_w"], flush=True)
    ok = (res["A_lemmas_2_1_2_2_2_4"]["nfail"] == 0 and res["B_separation"]["nfail"] == 0
          and res["C_pokesum"]["nfail"] == 0 and res["D_witnesses"]["s_prime_witness"]["pass"]
          and res["D_witnesses"]["pair_witness"]["pass"] and res["E_E1"]["pass"] and res["F_run01_w"]["pass"])
    res["ALL_PASS"] = ok
    json.dump(res, open(os.path.join(HERE, "xcontrols.json"), "w"), indent=1, default=str)
    print("ALL CONTROLS PASS" if ok else "SOME CONTROL FAILED")
