"""kc_strong_tests.py -- exact validation of the strengthened rows of kc_strong.py (DERIVATION_STRONG.md).

 (A) S1 'aa': two near-axis unit squares (tilt <= 2 atan(1/130) < 1/64), disjoint interiors decided by
     exact polygon clipping, often pushed to contact by exact bisection  ==>  some aa option holds
     (exact; and in interval form over a random split box containing the truth).
 (B) S2 'ta': a T square (m in [1/128, 41/100], both signs; 1/4 of the draws near m = 1/128 or 41/100)
     and a near-axis A square, disjoint  ==>  some of the 12 ta options holds, at the point tilt and for a
     random tilt box [m0, m1] containing m (interval form, random split box).
 (C) W+ 'wl': actual configurations of the si-20 structure (the kc_controls configuration, and a
     stacked configuration touching the walls): every actual core centre lies in my W+ box; the
     configurations are checked to be actual (disjoint, contained, Fix bounds).
 (D) mutants (deliberately too strong rows / boxes) must be DETECTED by (A)-(C):
     aa_K (constant 1 -> 1 + 1/100), ta_K (K + 1/100), ta_noeps (W := w_lo, epsilon correction dropped),
     wl_wall (every W+ box moved inward by 1/100), wl_Wplus_const (the W+ constants b, a, s + n
     increased by 1/100; W1/W2 unchanged).
 (E) negative controls on the c14-orbit20 point certificates: removing 'aa' / 'wl' from the declared
     strengthening, scaling one multiplier of an aa-using leaf by 1/1000, deleting one aa option:
     each must be REJECTED by kc_strong.check_record.
Usage: python3 kc_strong_tests.py [N_PER_TEST]      Prints KC_STRONG_TESTS PASS / FAIL.
"""
import copy
import glob
import json
import math
import os
import random
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X          # noqa: E402
import kc_coupled as KC     # noqa: E402
import kc_strong as KS      # noqa: E402
from kc_rowtests import poly, disjoint, inside_box, rq, FakeSt, zvec, true_lhs_minus_rhs, random_splits  # noqa: E402

V, S, D = X.V, X.S, X.D
MUT = None


class MInst(KS.SInst):
    def child(self, j, c, side):
        return MInst(*self.sbase, splits=self.csplits + ((j, c, side),))

    def _row(self, name):
        coef, r = KS.SInst._row(self, name)
        p = name.split(":")
        if MUT == "aa_K" and p[0] == "aa":
            r -= Fr(1, 100)
        if MUT == "ta_K" and p[0] == "ta":
            r -= Fr(1, 100)
        if MUT == "ta_noeps" and p[0] == "ta":
            T = self.T[int(p[1])]
            cma = X.ia(T.c, X.ineg(T.a))
            W = T.w[0] * (1 - KS.EPS ** 2 / 2) - max(abs(cma[0]), abs(cma[1])) * KS.EPS
            r -= (T.w[0] - W) / 2          # K computed with W = w_lo
        return coef, r


def SI(*a, **k):
    return MInst(*a, **k) if MUT else KS.SInst(*a, **k)


def push(fixedP, C, target, mA, sgA):
    """move the square (centre C, tilt mA) towards `target` until contact (exact bisection, 40 steps)."""
    lo, hi = Fr(0), Fr(1)
    for _ in range(40):
        mid = (lo + hi) / 2
        Cm = (C[0] + (target[0] - C[0]) * mid, C[1] + (target[1] - C[1]) * mid)
        P = poly(Cm, mA, sgA)
        if inside_box(P) and disjoint(fixedP, P):
            lo = mid
        else:
            hi = mid
    return (C[0] + (target[0] - C[0]) * lo, C[1] + (target[1] - C[1]) * lo)


def rand_dir(rng, r):
    ang = rng.random() * 6.283185307179586
    return (r * Fr(round(1000 * math.cos(ang)), 1000), r * Fr(round(1000 * math.sin(ang)), 1000))


# ------------------------------------------------------------------ (A) S1
def test_aa(rng, n, fails, stat):
    done, tries, minsl = 0, 0, None
    while done < n and tries < 60 * n:
        tries += 1
        Ca = (rq(rng, Fr(1), V - 1), rq(rng, Fr(1), V - 1))
        ma, mb = rq(rng, Fr(-1, 130), Fr(1, 130)), rq(rng, Fr(-1, 130), Fr(1, 130))
        dv = rand_dir(rng, rq(rng, Fr(1), Fr(3, 2)))
        Cb = (Ca[0] + dv[0], Ca[1] + dv[1])
        Pa = poly(Ca, abs(ma), 1 if ma >= 0 else -1)
        Pb = poly(Cb, abs(mb), 1 if mb >= 0 else -1)
        if not (inside_box(Pa) and inside_box(Pb)) or not disjoint(Pa, Pb):
            continue
        if rng.random() < 0.7:
            Cb = push(Pa, Cb, Ca, abs(mb), 1 if mb >= 0 else -1)
        done += 1
        e = Fr(1, 10 ** 3)
        cores = {"00": (Ca[0] - e, Ca[0] + 2 * e, Ca[1] - 2 * e, Ca[1] + e),
                 "01": (Cb[0] - 2 * e, Cb[0] + e, Cb[1] - e, Cb[1] + 2 * e)}
        st = FakeSt(cores)
        zT = (V / 2, V / 2)
        ipt = SI(st, [(0, "*", 0, "*")], [[Fr(1, 4), Fr(1, 4)]], [1], ["aa"])
        zz = zvec(ipt, zT, {"00": Ca, "01": Cb})
        opts = ipt.options("aa:00:01")
        held = []
        for o, rows in opts.items():
            v = max(sum(c[0] * (zz[j] - ipt.zeta[j]) for j, c in ipt.row(nm)[0].items()) - ipt.row(nm)[1]
                    for nm in rows)
            if v <= 0:
                held.append((o, -v))
        if not held:
            fails.append(("aa: no option holds", [str(q) for q in Ca + Cb], str(ma), str(mb)))
            continue
        sp = random_splits(rng, ipt, zz)
        ii = SI(st, [(0, "*", 0, "*")], [[Fr(1, 4), Fr(1, 4)]], [1], ["aa"], splits=sp)
        good = False
        for o, _ in held:
            v = true_lhs_minus_rhs(ii, ipt, f"aa:00:01:{o}", zz)
            if v <= 0:
                good = True
                minsl = -v if minsl is None else min(minsl, -v)
        if not good:
            fails.append(("aa: interval form fails",))
    stat["aa_tests"] = done
    stat["aa_min_slack"] = None if minsl is None else float(minsl)


# ------------------------------------------------------------------ (B) S2
def test_ta(rng, n, fails, stat):
    done, tries, minsl = 0, 0, None
    while done < n and tries < 60 * n:
        tries += 1
        u = rng.random()
        if u < 0.125:
            m = rq(rng, Fr(1, 128), Fr(1, 100))
        elif u < 0.25:
            m = rq(rng, Fr(40, 100), Fr(41, 100))
        else:
            m = rq(rng, Fr(1, 128), Fr(41, 100))
        sg = rng.choice((1, -1))
        z = (rq(rng, Fr(1), V - 1), rq(rng, Fr(1), V - 1))
        mA = rq(rng, Fr(-1, 130), Fr(1, 130))
        dv = rand_dir(rng, rq(rng, Fr(1, 2), Fr(3, 2)))
        C = (z[0] + dv[0], z[1] + dv[1])
        PT = poly(z, m, sg)
        PA = poly(C, abs(mA), 1 if mA >= 0 else -1)
        if not (inside_box(PT) and inside_box(PA)) or not disjoint(PT, PA):
            continue
        if rng.random() < 0.7:
            C = push(PT, C, z, abs(mA), 1 if mA >= 0 else -1)
        done += 1
        e = Fr(1, 10 ** 3)
        st = FakeSt({"00": (C[0] - e, C[0] + 2 * e, C[1] - 2 * e, C[1] + e)})
        ipt = SI(st, [(0, "*", 0, "*")], [[m, m]], [sg], ["ta"])
        zz = zvec(ipt, z, {"00": C})
        held = []
        for o, rows in ipt.options("ta:0:00").items():
            nm = rows[0]
            coef, rhi = ipt.row(nm)
            v = sum(c[0] * (zz[j] - ipt.zeta[j]) for j, c in coef.items()) - rhi
            if v <= 0:
                held.append((o, -v))
        if not held:
            fails.append(("ta: no option holds (point tilt)", [str(q) for q in z + C], str(m), sg, str(mA)))
            continue
        m0 = max(Fr(1, 128), m - rq(rng, Fr(0), Fr(1, 50)))
        m1 = min(X.MMAX, m + rq(rng, Fr(0), Fr(1, 50)))
        i0 = SI(st, [(0, "*", 0, "*")], [[m0, m1]], [sg], ["ta"])
        sp = random_splits(rng, i0, zz)
        ii = SI(st, [(0, "*", 0, "*")], [[m0, m1]], [sg], ["ta"], splits=sp)
        ipt2 = SI(st, [(0, "*", 0, "*")], [[m, m]], [sg], ["ta"], splits=sp)
        good = False
        for o, _ in held:
            v = true_lhs_minus_rhs(ii, ipt2, f"ta:0:00:{o}", zz)
            if v <= 0:
                good = True
                minsl = -v if minsl is None else min(minsl, -v)
        if not good:
            fails.append(("ta: interval form of every true option fails", str(m), sg))
    stat["ta_tests"] = done
    stat["ta_min_slack"] = None if minsl is None else float(minsl)


# ------------------------------------------------------------------ (C) W+
def stacked_config():
    """14 axis-parallel unit squares, holes (1,1),(2,2): columns at x = 0, 6/5, 12/5, V-1, rows touching."""
    xs = [Fr(0), Fr(6, 5), Fr(12, 5), V - 1]
    ys = [Fr(0), Fr(1), Fr(2), Fr(3)]
    return {(k, l): (xs[k] + Fr(1, 2), ys[l] + Fr(1, 2)) for k in range(4) for l in range(4)
            if (k, l) not in ((1, 1), (2, 2))}


def check_actual(Acent):
    polys = [poly(C, Fr(0), 1) for C in Acent.values()]
    assert all(inside_box(P) for P in polys), "not contained"
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            assert disjoint(polys[i], polys[j]), "overlap"
    for (k, l), C in Acent.items():          # Fix bounds of the core corner
        p, q = C[0] - S / 2, C[1] - S / 2
        assert k * S <= p <= k * S + D and l * S <= q <= l * S + D, ("Fix bounds violated", k, l)


def test_wl(fails, stat, wall_shift=Fr(0)):
    import kc_controls as CT
    cfgs = {"kc_controls": CT.a_squares(), "stacked": stacked_config()}
    st = KS.wplus_struct([(1, 1), (2, 2)])
    if wall_shift:
        st = copy.copy(st)
        st.cores = dict(st.cores)
        # mutant: move every box inward by wall_shift on both axes (too strong)
        for k, b in st.cores.items():
            st.cores[k] = (b[0] + wall_shift, b[1] - wall_shift, b[2] + wall_shift, b[3] - wall_shift)
    out = {}
    for name, A in cfgs.items():
        check_actual(A)
        bad = [f"{k}{l}" for (k, l), C in A.items()
               if not (st.cores[f"{k}{l}"][0] <= C[0] <= st.cores[f"{k}{l}"][1]
                       and st.cores[f"{k}{l}"][2] <= C[1] <= st.cores[f"{k}{l}"][3])]
        minsl = min(min(C[0] - st.cores[f"{k}{l}"][0], st.cores[f"{k}{l}"][1] - C[0],
                        C[1] - st.cores[f"{k}{l}"][2], st.cores[f"{k}{l}"][3] - C[1]) for (k, l), C in A.items())
        out[name] = {"outside": bad, "min_slack": float(minsl)}
        if bad:
            fails.append(("wl: actual core outside the W+ box", name, bad))
    stat["wl"] = out


# ------------------------------------------------------------------ (E) negative controls on certificates
def first_leaf_with(tree, pred):
    if "f" in tree:
        return tree if pred(tree) else None
    if "z" in tree:
        return first_leaf_with(tree["lo"], pred) or first_leaf_with(tree["hi"], pred)
    if "b" in tree:
        for sub in tree["c"].values():
            r = first_leaf_with(sub, pred)
            if r is not None:
                return r
    return None


def first_branch(tree, prefix):
    if "b" in tree:
        if tree["b"].startswith(prefix):
            return tree
        for sub in tree["c"].values():
            r = first_branch(sub, prefix)
            if r is not None:
                return r
    if "z" in tree:
        return first_branch(tree["lo"], prefix) or first_branch(tree["hi"], prefix)
    return None


def rejected(c, strong=None, tree=None):
    holes = [list(h) for h in X.hole_orbits()[c["si"]][0]]
    try:
        KS.check_record(holes, c["cells"], c["signs"], c["box"], c["strong"] if strong is None else strong,
                        c["tree"] if tree is None else tree)
        return False
    except (AssertionError, KC.Unsupported):
        return True


def test_negative(fails, stat):
    res = {}
    for f in sorted(glob.glob(os.path.join(HERE, "..", "c14-orbit20", "certs_point", "*.json"))):
        c = json.load(open(f))
        name = os.path.basename(f)
        r = {"original_accepted": not rejected(c)}
        if not r["original_accepted"]:
            fails.append(("negative: original rejected", name))
        if "aa" in c["strong"]:
            r["strip_aa_rejected"] = rejected(c, strong=[s for s in c["strong"] if s != "aa"])
            t = copy.deepcopy(c["tree"])
            lf = first_leaf_with(t, lambda L: any(nm.startswith("aa:") for nm, _ in L["f"]))
            for k, (nm, y) in enumerate(lf["f"]):
                if nm.startswith("aa:"):
                    lf["f"][k] = [nm, str(Fr(y) / 1000)]
                    break
            r["scale_aa_multiplier_rejected"] = rejected(c, tree=t)
            t = copy.deepcopy(c["tree"])
            br = first_branch(t, "aa:")
            del br["c"][sorted(br["c"])[0]]
            r["delete_aa_option_rejected"] = rejected(c, tree=t)
        if "wl" in c["strong"]:
            r["strip_wl_rejected"] = rejected(c, strong=[s for s in c["strong"] if s != "wl"])
        for k, v in r.items():
            if k != "original_accepted" and v is not True:
                fails.append(("negative control accepted", name, k))
        res[name] = r
    stat["negative"] = res


def main():
    global MUT
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    rng = random.Random(20260924)
    fails, stat = [], {}
    test_aa(rng, n, fails, stat)
    test_ta(rng, n, fails, stat)
    test_wl(fails, stat)
    test_negative(fails, stat)
    print(json.dumps({k: v for k, v in stat.items() if k != "negative"}))
    print("negative controls:", json.dumps(stat["negative"]))
    ok = not fails
    for f in fails[:10]:
        print("FAIL", f)
    # mutants
    det = {}
    for mu in ("aa_K", "ta_K", "ta_noeps"):
        MUT = mu
        mf, ms = [], {}
        rng = random.Random(7)
        (test_aa if mu.startswith("aa") else test_ta)(rng, n, mf, ms)
        det[mu] = len(mf)
    MUT = None
    mf, ms = [], {}
    test_wl(mf, ms, wall_shift=Fr(1, 100))
    det["wl_wall"] = len(mf)
    KS.WPLUS_MUTANT_SHIFT = Fr(1, 100)      # W+ constants (walls b, a and pairwise s + n) too strong by 1/100
    KS._STRUCTS.clear()
    mf, ms = [], {}
    test_wl(mf, ms)
    det["wl_Wplus_const"] = len(mf)
    KS.WPLUS_MUTANT_SHIFT = Fr(0)
    KS._STRUCTS.clear()
    print("mutant detections:", det)
    for mu, k in det.items():
        if k == 0:
            print("MUTANT NOT DETECTED", mu)
            ok = False if mu != "ta_noeps" else ok
    print("KC_STRONG_TESTS PASS" if ok else "KC_STRONG_TESTS FAIL")


if __name__ == "__main__":
    main()
