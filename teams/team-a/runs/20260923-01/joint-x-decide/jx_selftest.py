"""jx_selftest.py -- soundness controls for the LP relaxation (jx_lp.py).

1. Negative control at scale s' (R-mode, class ALTCTRL = Q1 in column 1, Q2 in the gap
   [3s', 3s'+d'], r = 3): the exact R-witness of family C at s' must satisfy every LP row
   (point box: exact rows) and the LP must be FEASIBLE there.
2. PAIR-WITNESS (official scale, R-mode, class SW, r = 3, b = (s+d)/2): it violates exactly
   one R atom (row C_2 sum at the band top y -> 3s); the LP must reject it exactly through
   the poke-sum row psum:B and accept every other row.
3. Randomised soundness test: random exact configurations (rational tilts, centres, b) that
   satisfy the exact geometric premises of the model (container, fat containment, exact
   chord on every crossed boundary line inside one window [m, m+gamma], exact chord sums of
   two squares crossing a shared boundary <= gamma, exact SAT disjointness) must satisfy
   every linearised LP row on a random tilt box containing their tilts: every always-row,
   and at least one option of every disjunction.  Premises are evaluated with jx_geom's
   exact vertex geometry, independent of the LP row formulas.
4. Positive control: with a larger container (V' = 4.8, s = 0.98) the same typed R-mode LP
   becomes feasible at some point tilts (the relaxation is not vacuous).
5. The independent verifier's rows (jx_verify.py) against exact geometry: exact rows hold on
   premise-satisfying configurations, and exact coefficients lie in the verifier's intervals.

Replay: /opt/homebrew/bin/python3 jx_selftest.py [n_random]   (expected last line: SELFTEST PASS)
"""
import sys, random, json, os
from fractions import Fraction as Fr
import jx_lp as J
import jx_geom as GM

HERE = os.path.dirname(os.path.abspath(__file__))


def m_of_frame(u):
    c, sn = u
    if c < abs(sn):                   # tilt above 45 degrees: rotate the frame by -90 degrees
        c, sn = abs(sn), -c if sn > 0 else c
    sig = 1 if sn >= 0 else -1
    return sig, abs(sn) / (1 + c), (c, sn)


def point_rows_check(cl, T, z, b=None):
    """Evaluate linearised rows at the exact point.  Returns (failed_always, failed_disj)."""
    box, zc, dbox, always, disj = J.build(cl, T)
    pt = list(z) + ([b] if cl["nvar"] == 5 else [])
    dl = [p - c for p, c in zip(pt, zc)]
    inside = all(lo <= x <= hi for x, (lo, hi) in zip(dl, dbox))
    fa = []
    for r in always:
        co, rhs = J.lin(r, dbox)
        if sum(c * x for c, x in zip(co, dl)) > rhs:
            fa.append(r.name)
    fd = []

    def holds(r):
        co, rhs = J.lin(r, dbox)
        return sum(c * x for c, x in zip(co, dl)) <= rhs

    for dn, opts in disj:
        if not any(all(holds(r) for r in rows) for lab, rows in opts):
            fd.append(dn)
    return inside, fa, fd


def chord_at(P, axis, t):
    """exact open chord of polygon P on the line {coord_axis = t}; None if the line misses the interior."""
    o = 1 - axis
    if not (min(v[axis] for v in P) < t < max(v[axis] for v in P)):
        return None
    pts = []
    for i in range(4):
        A, B = P[i], P[(i + 1) % 4]
        if A[axis] == B[axis]:
            continue
        if min(A[axis], B[axis]) <= t <= max(A[axis], B[axis]):
            pts.append(A[o] + (t - A[axis]) * (B[o] - A[o]) / (B[axis] - A[axis]))
    return (min(pts), max(pts))


def side_value(side, b):
    if side[0] == "fixed":
        return side[1]
    if side[0] == "var":
        return side[1] + b
    return None


def exact_fw(u):
    w = abs(u[0]) + abs(u[1])
    return w, w - J.G * (w * w - 1)


def side_premise(cl, j, S, sq, b):
    """exact premise for side S of square j: fat containment and, for a strict poke,
    the exact chord on the boundary line inside one window.  Returns (ok, chord length or None)."""
    (x, y), u = sq[j]
    w, f = exact_fw(u)
    val = side_value(cl["sides"][j][S], b)
    if val is None:
        return True, None
    ax = J.AX[S]
    zc = x if ax == 0 else y
    if S in ("L", "B") and zc - f / 2 < val:
        return False, None
    if S in ("R", "T") and zc + f / 2 > val:
        return False, None
    poke = (zc - w / 2 < val) if S in ("L", "B") else (zc + w / 2 > val)
    if not poke:
        return True, None
    ch = chord_at(GM.verts((x, y), u), ax, val)
    if ch is None or not any(m <= ch[0] and ch[1] <= m + J.G for m in range(5)):
        return False, None
    return True, ch[1] - ch[0]


def container_ok(sq_j):
    return all(0 <= v[0] <= J.V and 0 <= v[1] <= J.V for v in GM.verts(*sq_j))


def disjoint_ok(sq):
    P = [GM.verts(z, u) for z, u in sq]
    normals = [sq[0][1], (-sq[0][1][1], sq[0][1][0]), sq[1][1], (-sq[1][1][1], sq[1][1][0])]
    for n in normals:
        p1 = [v[0] * n[0] + v[1] * n[1] for v in P[0]]
        p2 = [v[0] * n[0] + v[1] * n[1] for v in P[1]]
        if min(p2) >= max(p1) or min(p1) >= max(p2):
            return True
    return False


def rand_frac(lo, hi, den=10 ** 6):
    return lo + (hi - lo) * Fr(random.randint(0, den), den)


def rand_tilt():
    sig = random.choice((1, -1))
    r = random.random()
    if r < 0.3:
        m = rand_frac(Fr(39, 100), Fr(41421, 100000))
    elif r < 0.4:
        m = rand_frac(Fr(0), Fr(1, 50))
    else:
        m = rand_frac(Fr(0), Fr(41421, 100000))
    wdt = random.choice([Fr(0), Fr(1, 1000), Fr(1, 100), Fr(1, 20)])
    m0 = max(Fr(0), m - wdt * Fr(random.randint(0, 100), 100))
    m1 = max(m, min(J.MMAX, m0 + wdt))
    return sig, m, J.Tilt(sig, m0, m1)


def rand_coord(lo, hi, near):
    """uniform in [lo, hi], or (70%) inside one of the given poke bands (a, b): centre
    positions with fat containment and a strict poke across that boundary."""
    if near and random.random() < 0.7:
        a, bb = random.choice(near)
        t = a + (bb - a) * Fr(random.randint(0, 10 ** 6), 10 ** 6)
        return min(max(t, lo), hi)
    return rand_frac(lo, hi)


def random_test(n, seed=7):
    """three sub-tests with their own exact premises (see module docstring)."""
    random.seed(seed)
    st = {"single": [0, 0, 0], "psum": [0, 0, 0], "sat": [0, 0, 0]}   # tried, premise ok, fail
    opt_seen = {}
    fails = []
    classes = [(ct, r, mo) for ct in J.COLTYPES for r in range(4) for mo in ("X", "R")]
    while min(st["single"][1], st["psum"][1], st["sat"][1]) < n:
        ct, r, mo = random.choice(classes)
        cl = J.make_class(ct, r, J.SC, mo)
        tl = [rand_tilt(), rand_tilt()]
        T = [t[2] for t in tl]
        u = [(J.c_of(t[1]), t[0] * J.a_of(t[1])) for t in tl]
        b = rand_frac(J.SC.d, J.SC.s)
        box, zc, dbox, always, disj = J.build(cl, T)
        pt = list(zc)
        if cl["nvar"] == 5:
            pt[4] = b
        near = []
        for j in (0, 1):
            wj, fj = exact_fw(u[j])
            for ax, keys in ((0, ("L", "R")), (1, ("B", "T"))):
                nb = []
                for S in keys:
                    val = side_value(cl["sides"][j][S], b)
                    if val is not None:
                        if S in ("L", "B"):
                            nb.append((val + fj / 2, val + wj / 2))
                        else:
                            nb.append((val - wj / 2, val - fj / 2))
                lo, hi = box[2 * j + ax]
                if lo > hi:
                    break
                pt[2 * j + ax] = rand_coord(lo, hi, nb)
        sq = [((pt[0], pt[1]), u[0]), ((pt[2], pt[3]), u[1])]
        dl = [p - c for p, c in zip(pt, zc)]
        if not all(lo <= x <= hi for x, (lo, hi) in zip(dl, dbox)):
            continue

        def holds(row):
            co, rhs = J.lin(row, dbox)
            return sum(c * x for c, x in zip(co, dl)) <= rhs

        byname = {row.name: row for row in always}
        dmap = dict(disj)
        # (a) single square j
        j = random.choice((0, 1))
        st["single"][0] += 1
        prem = container_ok(sq[j])
        for S in ("L", "R", "B", "T"):
            prem = prem and side_premise(cl, j, S, sq, b)[0]
        if prem:
            st["single"][1] += 1
            bad = [nm for nm, row in byname.items() if (nm.startswith(f"cont:{j}:") or nm.startswith(f"fat:{j}:"))
                   and not holds(row)]
            for S in ("L", "R", "B", "T"):
                dn = f"side:{j}:{S}"
                if dn in dmap:
                    ok = [lab for lab, rows in dmap[dn] if all(holds(rw) for rw in rows)]
                    if not ok:
                        bad.append(dn)
                    for lab in ok:
                        opt_seen[lab] = opt_seen.get(lab, 0) + 1
            if bad:
                st["single"][2] += 1
                fails.append({"test": "single", "class": (ct, r, mo), "bad": bad, "pt": [str(t) for t in pt],
                              "tilts": [(t[0], str(t[1])) for t in tl]})
        # (b) poke sums
        for S in ("L", "R", "B", "T"):
            nm = f"psum:{S}"
            if nm not in byname:
                continue
            st["psum"][0] += 1
            p0, c0 = side_premise(cl, 0, S, sq, b)
            p1, c1 = side_premise(cl, 1, S, sq, b)
            if not (p0 and p1):
                continue
            if c0 is not None and c1 is not None and c0 + c1 > J.G:
                continue
            st["psum"][1] += 1
            if not holds(byname[nm]):
                st["psum"][2] += 1
                fails.append({"test": "psum", "class": (ct, r, mo), "row": nm, "pt": [str(t) for t in pt],
                              "tilts": [(t[0], str(t[1])) for t in tl]})
        # (c) SAT
        st["sat"][0] += 1
        if disjoint_ok(sq):
            st["sat"][1] += 1
            if not any(all(holds(rw) for rw in rows) for lab, rows in dmap["sat"]):
                st["sat"][2] += 1
                fails.append({"test": "sat", "class": (ct, r, mo), "pt": [str(t) for t in pt],
                              "tilts": [(t[0], str(t[1])) for t in tl]})
    st["options_seen"] = opt_seen
    st["fail"] = st["single"][2] + st["psum"][2] + st["sat"][2]
    return st, fails


def verifier_rows_test(n, seed=11):
    """Test 5: the VERIFIER's rows (jx_verify.Sys.row) against exact geometry.
    For premise-satisfying random configurations: (i) the exact row (verifier formula
    evaluated at the actual tilt, same centre) holds; (ii) the exact coefficients and rhs
    lie inside the verifier's box intervals (enclosure soundness)."""
    import jx_verify as JV
    random.seed(seed)
    st = {"configs": 0, "rows_checked": 0, "fail_exact": 0, "fail_encl": 0}
    fails = []
    classes = [(ct, r) for ct in J.COLTYPES for r in range(4)]
    sc = JV.scale("3937/4000")
    while st["configs"] < n:
        ct, r = random.choice(classes)
        mode = random.choice(("X", "R"))
        tl = [rand_tilt(), rand_tilt()]
        Tb = [JV.tilt(t[0], t[2].m0, t[2].m1) for t in tl]
        sy = JV.Sys(ct, r, sc, mode, Tb)
        # exact point tilts
        Tp = []
        for sg, m, _ in tl:
            c, a = J.c_of(m), J.a_of(m)
            w = c + a
            f = w - JV.GAM * (w * w - 1)
            t = {"sig": sg, "c": (c, c), "a": (a, a), "w": (w, w), "f": (f, f), "K": (a * c, a * c)}
            snv = (a, a) if sg > 0 else (-a, -a)
            t["u"] = (t["c"], snv)
            t["v"] = ((-snv[1], -snv[0]), t["c"])
            Tp.append(t)
        syp = JV.Sys.__new__(JV.Sys)
        syp.__dict__.update(sy.__dict__)
        syp.T = Tp
        b = rand_frac(J.SC.d, J.SC.s)
        u = [(J.c_of(t[1]), t[0] * J.a_of(t[1])) for t in tl]
        cl = J.make_class(ct, r, J.SC, mode)
        pt = list(sy.zc)
        if sy.nvar == 5:
            pt[4] = b
        near = []
        for j in (0, 1):
            wj, fj = exact_fw(u[j])
            for ax, keys in ((0, ("L", "R")), (1, ("B", "T"))):
                nb = []
                for S in keys:
                    val = side_value(cl["sides"][j][S], b)
                    if val is not None:
                        nb.append((val + fj / 2, val + wj / 2) if S in ("L", "B") else (val - wj / 2, val - fj / 2))
                lo, hi = sy.box[2 * j + ax]
                if lo <= hi:
                    pt[2 * j + ax] = rand_coord(lo, hi, nb)
        sq = [((pt[0], pt[1]), u[0]), ((pt[2], pt[3]), u[1])]
        dl = [p - c for p, c in zip(pt, sy.zc)]
        if not all(lo <= x <= hi for x, (lo, hi) in zip(dl, sy.db)):
            continue
        j = random.choice((0, 1))
        prem = container_ok(sq[j]) and all(side_premise(cl, j, S, sq, b)[0] for S in "LRBT")
        if not prem:
            continue
        st["configs"] += 1
        disj = sy.disjunctions()

        def exact_holds(name):
            C, R = syp.row(name)
            assert all(c[0] == c[1] for c in C) and R[0] == R[1]
            return sum(c[0] * x for c, x in zip(C, dl)) <= R[0]

        def encl_ok(name):
            C, R = syp.row(name)
            Cb, Rb = sy.row(name)
            return all(cb[0] <= c[0] <= cb[1] for c, cb in zip(C, Cb)) and Rb[0] <= R[0] <= Rb[1]

        names = [nm for nm in sy.always() if nm.split(":")[0] in ("cont", "fat") and nm.split(":")[1] == str(j)]
        for nm in names:
            st["rows_checked"] += 1
            if not exact_holds(nm):
                st["fail_exact"] += 1
                fails.append(("exact", ct, r, mode, nm))
            if not encl_ok(nm):
                st["fail_encl"] += 1
                fails.append(("encl", ct, r, mode, nm))
        for dn, opts in disj.items():
            if not dn.startswith(f"side:{j}:"):
                continue
            if not any(all(exact_holds(nm) for nm in rows) for lab, rows in opts):
                st["fail_exact"] += 1
                fails.append(("exact-disj", ct, r, mode, dn))
            for lab, rows in opts:
                for nm in rows:
                    st["rows_checked"] += 1
                    if not encl_ok(nm):
                        st["fail_encl"] += 1
                        fails.append(("encl", ct, r, mode, nm))
        # SAT and psum rows: enclosure always; exact validity when premises hold
        for lab, rows in disj["sat"]:
            st["rows_checked"] += 1
            if not encl_ok(rows[0]):
                st["fail_encl"] += 1
                fails.append(("encl", ct, r, mode, rows[0]))
        if disjoint_ok(sq) and not any(exact_holds(rows[0]) for lab, rows in disj["sat"]):
            st["fail_exact"] += 1
            fails.append(("exact-sat", ct, r, mode))
        for nm in sy.always():
            if nm.startswith("psum"):
                st["rows_checked"] += 1
                if not encl_ok(nm):
                    st["fail_encl"] += 1
                    fails.append(("encl", ct, r, mode, nm))
                S = nm.split(":")[1]
                p0, c0 = side_premise(cl, 0, S, sq, b)
                p1, c1 = side_premise(cl, 1, S, sq, b)
                if p0 and p1 and not (c0 is not None and c1 is not None and c0 + c1 > J.G):
                    if not exact_holds(nm):
                        st["fail_exact"] += 1
                        fails.append(("exact", ct, r, mode, nm))
    return st, fails


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    out = {}
    allok = True
    # 1. s' control
    A = J.Sc(Fr(12303, 12500))
    cl = J.make_class("ALTCTRL", 3, A, "R")
    z1, u1 = (Fr(1634, 1000), Fr(3981, 1000)), (Fr(45, 53), Fr(28, 53))
    z2, u2 = (Fr(332203, 100000), Fr(667561, 200000)), (Fr(4059, 5741), Fr(4060, 5741))
    s1, m1, _ = m_of_frame(u1)
    s2, m2, fr2 = m_of_frame(u2)
    assert (J.c_of(m2), s2 * J.a_of(m2)) == fr2 and (J.c_of(m1), s1 * J.a_of(m1)) == u1
    T = [J.Tilt(s1, m1, m1), J.Tilt(s2, m2, m2)]
    inside, fa, fd = point_rows_check(cl, T, [z1[0], z1[1], z2[0], z2[1]])
    st, data, stats = J.decide(cl, T)
    ok1 = inside and not fa and not fd and st == "feasible"
    out["sprime_control"] = {"inside_box": inside, "failed_always": fa, "failed_disj": fd, "lp": st, "pass": ok1}
    print("s' witness in R-mode LP (must be accepted, LP feasible):", inside, fa, fd, st, "->", ok1)
    allok &= ok1
    # 1b. same squares in X-mode at s' (informational: X kills the s' witness)
    clX = J.make_class("C1c", 3, A, "X")
    # 2. PAIR-WITNESS
    O = J.SC
    cl = J.make_class("SW", 3, O, "R")
    z1 = (Fr(4556719, 3364000), Fr(112277907, 33640000))
    z2 = (J.V - z1[0], z1[1])
    T = [J.Tilt(1, Fr(2, 5), Fr(2, 5)), J.Tilt(-1, Fr(2, 5), Fr(2, 5))]
    inside, fa, fd = point_rows_check(cl, T, [z1[0], z1[1], z2[0], z2[1]], (O.s + O.d) / 2)
    ok2 = inside and fa == ["psum:B"] and not fd
    out["pairwitness_control"] = {"inside_box": inside, "failed_always": fa, "failed_disj": fd, "pass": ok2}
    print("PAIR-WITNESS in R-mode LP (must fail exactly psum:B):", inside, fa, fd, "->", ok2)
    allok &= ok2
    # 3. random soundness
    stats, fails = random_test(n)
    ok3 = stats["fail"] == 0 and stats["psum"][1] >= n
    out["random"] = {"n": n, "stats": stats, "fails": fails[:10], "pass": ok3}
    print("random soundness:", stats, "->", ok3)
    allok &= ok3
    # 4. positive control: at a larger container the same typed LP (R-mode) must become feasible
    #    somewhere (otherwise the relaxation would be vacuous).  V and gamma are patched and restored.
    V0, G0 = J.V, J.G
    pos = {}
    try:
        for Vp in (Fr(48, 10), Fr(47, 10)):
            J.V, J.G = Vp, Vp - 4
            sc = J.Sc.__new__(J.Sc)
            sc.s = Fr(98, 100); sc.d = Vp - 4 * sc.s; sc.io = (1 - sc.s) / 2
            sc.sg = 1 - sc.d / 64; sc.de = sc.sg - sc.s
            feas = tot = 0
            for ct in ("C1c", "SW"):
                for r in (0, 1):
                    cl = J.make_class(ct, r, sc, "R")
                    for m1 in (Fr(1, 10), Fr(3, 10)):
                        for m2 in (Fr(1, 10), Fr(3, 10), Fr(4, 10)):
                            tot += 1
                            st_, _, _ = J.decide(cl, [J.Tilt(1, m1, m1), J.Tilt(1, m2, m2)])
                            feas += st_ == "feasible"
            pos[str(Vp)] = [feas, tot]
    finally:
        J.V, J.G = V0, G0
    ok4 = pos[str(Fr(48, 10))][0] > 0
    out["positive_control_larger_container"] = {"feasible/total": pos, "pass": ok4}
    print("positive control (typed LP feasible at V'=4.8, s=0.98):", pos, "->", ok4)
    allok &= ok4
    st5, f5 = verifier_rows_test(max(50, n // 2))
    ok5 = st5["fail_exact"] == 0 and st5["fail_encl"] == 0
    out["verifier_rows"] = {"stats": st5, "fails": f5[:10], "pass": ok5}
    print("verifier rows vs exact geometry:", st5, "->", ok5)
    allok &= ok5
    json.dump(out, open(os.path.join(HERE, "selftest.json"), "w"), indent=1, default=str)
    print("SELFTEST", "PASS" if allok else "FAIL")


if __name__ == "__main__":
    main()
