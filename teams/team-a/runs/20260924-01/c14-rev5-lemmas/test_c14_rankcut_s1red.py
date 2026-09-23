"""test_c14_rankcut_s1red.py -- tests of the integration module c14_rankcut_s1red.py (worker
c14-rev5-lemmas).  Explicit raises only (no assert statements), so the file itself is valid under -O.

  python3 test_c14_rankcut_s1red.py      -> pure tests P1-P7 and kernel tests K1-K5; 'TESTS PASS'
  python3 -O test_c14_rankcut_s1red.py   -> pure tests P1-P7, and K0: every host-kernel loader must
                                            REFUSE (the host kernels rely on assert); 'TESTS PASS (-O)'
Kernel tests read (never write) the pinned kernels and certificates of c14-orbit20, c14-orbit20-2,
c14r2-kernelA-coupled and c14-merge, and the reduced point certificates / demo tiles of this directory
(run the replay steps in REPORT.txt first: reduce-point and build_demo_tiles.py).
"""
import copy
import gzip
import itertools
import json
import os
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14_rankcut_s1red as M   # noqa: E402

R, MMIN, MMAX = M.R, M.MMIN, M.MMAX
RESULTS = []


def ok(cond, msg):
    if not cond:
        raise RuntimeError("TEST FAILED: " + msg)


def expect_fail(fn, *subs):
    try:
        fn()
    except Exception as e:     # noqa: BLE001 -- any rejection counts, the message is checked
        txt = repr(e) + " " + " ".join(str(a) for a in getattr(e, "args", ()))
        ok(all(s in txt for s in subs), "wrong rejection message: %r (wanted %r)" % (txt[:300], subs))
        return txt
    raise RuntimeError("TEST FAILED: expected a rejection containing %r" % (subs,))


def lcg(seed):
    x = seed
    while True:
        x = (x * 6364136223846793005 + 1442695040888963407) % (2 ** 64)
        yield x >> 11


# ------------------------------------------------------------------ pure tests
def P1_constants():
    M.check_constants()
    ok(M.width(R) < M.W0 < M.width(R + F(1, 2 ** 32)), "bracket")
    RESULTS.append("P1 constants")


def P2_contains():
    ok(M.rank_cut_contains([[MMIN, R], [MMIN, R]]), "closed corner box in cut")
    ok(not M.rank_cut_contains([[MMIN, R + F(1, 2 ** 40)], [MMIN, R]]), "box beyond r not in cut")
    ok(M.rank_cut_contains([[MMIN, R], [R, MMAX], [MMIN, F(1, 64)]]), "triple with two small coords")
    ok(not M.rank_cut_contains([[MMIN, R], [R, MMAX], [F(1, 10), MMAX]]), "triple with one small coord")
    ok(M.rank_cut_contains([[F(1, 64), F(1, 64)], [F(1, 64), F(1, 64)]]), "old witness point box")
    expect_fail(lambda: M.rank_cut_contains([[MMIN, R]]), "pair or triple")
    expect_fail(lambda: M.rank_cut_contains([[MMIN, R]] * 4), "pair or triple")
    expect_fail(lambda: M.rank_cut_contains([[R, MMIN], [MMIN, R]]), "lo <= hi")
    ok(M.rank_cut_status([[MMIN, R], [MMIN, R]]) == "cut", "status cut")
    ok(M.rank_cut_status([[MMIN, MMAX], [MMIN, MMAX]]) == "straddle", "status straddle")
    ok(M.rank_cut_status([[R, MMAX], [MMIN, MMAX]]) == "clear", "status clear (boundary contact only)")
    RESULTS.append("P2 rank_cut_contains/status")


def P3_pieces():
    g = lcg(20260924)
    grid = [MMIN, F(1, 64), F(1, 32), R - F(1, 2 ** 20), R, R + F(1, 2 ** 20), F(1, 16), F(1, 8), MMAX]
    n = 0
    for N in (2, 3):
        for _ in range(150 if N == 2 else 60):
            box = []
            for i in range(N):
                a, b = sorted((grid[next(g) % len(grid)], grid[next(g) % len(grid)]))
                if a == b:
                    b = min(MMAX, a + F(1, 1000))
                    if a == b:
                        a = b - F(1, 1000)
                box.append((a, b))
            box = tuple(box)
            pcs = M.rank_cut_kept_pieces(box)
            for pc in pcs:
                ok(all(box[i][0] <= pc[i][0] and pc[i][1] <= box[i][1] for i in range(N)), "piece inside box")
                ok(sum(1 for i in range(N) if pc[i][0] >= R) >= N - 1, "piece meets the cut only on its boundary")
            ok(M.exact_cover([box], pcs + M.cut_pieces(N)), "box covered by pieces and cut")
            if M.rank_cut_status(box) == "cut":
                ok(M.exact_cover([box], M.cut_pieces(N)), "cut box covered by the cut")
            n += 1
    # negative: a straddling pair box minus one piece is NOT covered
    box = ((MMIN, F(1, 8)), (MMIN, F(1, 8)))
    pcs = M.rank_cut_kept_pieces(box)
    ok(len(pcs) == 2, "two pieces")
    ok(not M.exact_cover([box], pcs[1:] + M.cut_pieces(2)), "dropping a piece loses coverage")
    ok(not M.exact_cover([box], pcs), "without the cut the pieces do not cover")
    RESULTS.append("P3 kept pieces on %d random boxes (+2 negative)" % n)


def P4_exact_cover():
    q = [((F(0), F(1, 2)), (F(0), F(1, 2))), ((F(1, 2), F(1)), (F(0), F(1, 2))),
         ((F(0), F(1, 2)), (F(1, 2), F(1))), ((F(1, 2), F(1)), (F(1, 2), F(1)))]
    ok(M.exact_cover([((F(0), F(1)), (F(0), F(1)))], q), "four quadrants")
    ok(not M.exact_cover([((F(0), F(1)), (F(0), F(1)))], q[:3]), "three quadrants")
    thin = q[:3] + [((F(1, 2), F(1)), (F(1, 2), F(1, 2)))]         # degenerate box: no area
    ok(not M.exact_cover([((F(0), F(1)), (F(0), F(1)))], thin), "degenerate cover box")
    ok(M.union_area2(q[:3]) == F(3, 4), "area")
    expect_fail(lambda: M.exact_cover([((F(0), F(0)), (F(0), F(1)))], q), "nondegenerate")
    RESULTS.append("P4 exact_cover")


def singles_open(si, cell, sign):
    p = os.path.join(M.ROOT, "teams/team-a/runs/20260923-01/c14-merge/certs/singles_summary.json")
    for r in json.load(open(p)):
        if r["si"] == si and "".join(str(x) for x in r["regions"][0]) == cell and r["signs"][0] == sign:
            return [b[0] for b in r["open"]]
    raise RuntimeError("single not found")


def P5_fdomain():
    out = {}
    for s1, s2 in itertools.product((1, -1), repeat=2):
        L1, L2 = singles_open(20, "0101", s1), singles_open(20, "0202", s2)
        prod = M.fdomain_expected([L1, L2], mode=None)
        drop = M.fdomain_expected([L1, L2], mode="drop")
        clip = M.fdomain_expected([L1, L2], mode="clip")
        ok(drop == prod, "si 20: no F-domain initial box lies inside the cut (drop removes nothing)")
        ok(M.exact_cover(sorted(prod), sorted(clip) + M.cut_pieces(2)), "clip + cut covers the F-domain")
        ok(not M.exact_cover(sorted(prod), sorted(clip)), "clip alone does not cover (the cut is used)")
        ok(len(clip) == len(prod) + 1, "exactly one straddling corner box, replaced by two pieces")
        out["%+d%+d" % (s1, s2)] = [len(prod), len(clip)]
    RESULTS.append("P5 si-20 F-domains (0101,0202): product/clip sizes %s" % out)


def P6_s1():
    ok(M.fix_signs("12", "21") == (1, -1), "Fix signs of 12:21")
    ok(M.s1_reduced_option_names(1, -1) == ("x+-", "y-+"), "kept names 12:21")
    expect_fail(lambda: M.fix_signs("12", "13"), "not sign-determined")
    expect_fail(lambda: M.fix_signs("12", "22"), "not sign-determined")
    for a, b in itertools.combinations([f"{k}{l}" for k in range(4) for l in range(4)], 2):
        diag = a[0] != b[0] and a[1] != b[1]
        if diag:
            sx, sy = M.fix_signs(a, b)
            ok((sx > 0) == (int(b[0]) > int(a[0])) and (sy > 0) == (int(b[1]) > int(a[1])), "sign pattern")
        else:
            expect_fail(lambda: M.fix_signs(a, b), "not sign-determined")
    cv = {"12": 0, "21": 2}
    lo = [F(1), F(2), F(3), F(1)]
    hi = [F(2), F(3), F(4), F(2)]
    o = M.s1_reduced_options_for("ad:12:21", lo, hi, cv, {"aa"})
    ok(o == {"x+-": ["aa:12:21:x+-"], "y-+": ["aa:12:21:y-+"]}, "options dict")
    expect_fail(lambda: M.s1_reduced_options_for("ad:12:21", lo, hi, cv, set()), "requires the S1 rows")
    expect_fail(lambda: M.s1_reduced_options_for("ad:21:12", lo, hi, {"12": 0, "21": 2}, {"aa"}), "ordered")
    hi2 = list(hi)
    hi2[1] = F(5, 2) + F(3)            # Y range of 12 now overlaps that of 21: refused
    lo2 = list(lo)
    lo2[3] = F(1)
    hi2[3] = F(4)
    expect_fail(lambda: M.s1_reduced_options_for("ad:12:21", lo2, hi2, cv, {"aa"}), "not sign-determined")
    RESULTS.append("P6 reduced S1 names/signs (72 diagonal pairs determined, 48 refused)")


def P7_header():
    good = {"cells": ["0101", "0202"], "rank_cut": {"tag": M.RANK_CUT_TAG, "r": str(R), "class": "C14-exactly-three",
                                                    "depends": M.DEPENDS_RANK_CUT}}
    ok(M.header_rank_cut(good), "good header")
    ok(not M.header_rank_cut({"cells": ["0101", "0202"]}), "absent")
    for key, val, sub in (("r", str(R + F(1, 2 ** 32)), "rank_cut r"), ("class", "C13", "exactly-three"),
                          ("tag", "x", "tag"), ("depends", ["nothing"], "H16-R3")):
        h = copy.deepcopy(good)
        h["rank_cut"][key] = val
        expect_fail(lambda: M.header_rank_cut(h), sub)
    h = copy.deepcopy(good)
    h["cells"] = ["0101"]
    expect_fail(lambda: M.header_rank_cut(h), "pair/triple")
    RESULTS.append("P7 header checks")


# ------------------------------------------------------------------ kernel tests
PT = os.path.join(M.ROOT, "teams/team-a/runs/20260923-03/c14-orbit20/certs_point")
RED = os.path.join(HERE, "reduced_point")


def first(tree, pred):
    if pred(tree):
        return tree
    kids = list(tree["c"].values()) if "b" in tree else ([tree["lo"], tree["hi"]] if "z" in tree else [])
    for k in kids:
        f = first(k, pred)
        if f is not None:
            return f
    return None


def pcheck(kernel, c):
    M.check_strong_for_tree(c, c["tree"])
    return M.kernel_check(kernel, c.get("holes", [[1, 1], [2, 2]]), c["cells"], c["signs"], M.as_box(c["box"]),
                          c.get("strong", []), c["tree"])


def K1_points():
    names = ["pt_0202_mp_aa", "pt_0101_pm_aa"]
    for kern in ("o20", "kc"):
        for nm in names:
            orig = json.load(open(os.path.join(PT, nm + ".json")))
            red = json.load(open(os.path.join(RED, nm + "_ad.json")))
            t, nb, nd = M.reduce_tree(orig["tree"], set(orig["aa_pairs"]))
            ok(t == red["tree"], "stored reduced cert equals a fresh reduction")
            n1 = pcheck(kern, orig)
            n2 = pcheck(kern, red)
            ok(n2 == n1 - nd, "leaf count drops by the dropped one-leaf subtrees")
    RESULTS.append("K1 original + reduced point certs accepted by o20 and kc")


def K2_mutations():
    base = json.load(open(os.path.join(RED, "pt_0202_mp_aa_ad.json")))
    muts = {}

    def m_drop_child(c):
        n = first(c["tree"], lambda t: t.get("b", "").startswith("ad:"))
        del n["c"]["y-+"]

    def m_bad_pair(c):
        n = first(c["tree"], lambda t: t.get("b", "").startswith("ad:"))
        n["b"] = "ad:12:13"

    def m_row_off_path(c):
        n = first(c["tree"], lambda t: t.get("b", "").startswith("ad:"))
        leaf = first(n["c"]["x+-"], lambda t: "f" in t)
        leaf["f"].append(["aa:12:21:x++", "1"])

    def m_no_aa(c):
        c["strong"] = [x for x in c["strong"] if x != "aa"]

    def m_rename_child(c):
        n = first(c["tree"], lambda t: t.get("b", "").startswith("ad:"))
        n["c"]["y+-"] = n["c"].pop("y-+")

    def m_no_tag(c):
        del c["s1_reduced"]

    def m_order(c):
        n = first(c["tree"], lambda t: t.get("b", "").startswith("ad:"))
        n["b"] = "ad:21:12"
    table = [(m_drop_child, "options incomplete"), (m_bad_pair, "not sign-determined"),
             (m_row_off_path, "row not on path"), (m_no_aa, "S1 rows"), (m_rename_child, "options incomplete"),
             (m_no_tag, "s1_reduced header tag"), (m_order, "ordered")]
    for kern in ("o20", "kc"):
        for fn, sub in table:
            c = copy.deepcopy(base)
            fn(c)
            msg = expect_fail(lambda: pcheck(kern, c), sub)
            muts[kern + ":" + fn.__name__] = msg[:80]
        # the kernel-level guard alone (header check bypassed): 'ad' without the S1 rows
        c = copy.deepcopy(base)
        m_no_aa(c)
        msg = expect_fail(lambda: M.kernel_check(kern, [[1, 1], [2, 2]], c["cells"], c["signs"], M.as_box(c["box"]),
                                                 c["strong"], c["tree"]), "S1 rows")
        muts[kern + ":m_no_aa_kernel_only"] = msg[:80]
    RESULTS.append("K2 %d mutations of a reduced cert rejected by both kernels" % len(muts))
    return muts


def K3_tiles():
    base = os.path.join(HERE, "demo_tiles", "DEMO_X_0101-0102_mm_rk")
    hdr, recs = M.read_tile(base)
    special = [r for r in recs if "rk" in r or "rkclip" in r]
    clear = [r for r in recs if "tree" in r]
    for kern in ("o20", "kc"):
        leaves, st = M.verify_tile_records(kern, hdr, special)
        ok(st["rk"] == 3 and st["rkclip"] == 1, "demo special records")
        # mutations
        r = copy.deepcopy(clear[0])
        r2 = {"box": r["box"], "rk": M.RANK_CUT_TAG}
        expect_fail(lambda: M.verify_tile_records(kern, hdr, [r2]), "not inside the cut")
        h0 = {k: v for k, v in hdr.items() if k != "rank_cut"}
        expect_fail(lambda: M.verify_tile_records(kern, h0, special[:1]), "does not declare the rank cut")
        rc = copy.deepcopy([x for x in special if "rkclip" in x][0])
        rc["rkclip"][0]["box"][0][0] = str(F(rc["rkclip"][0]["box"][0][0]) + F(1, 2 ** 40))
        expect_fail(lambda: M.verify_tile_records(kern, hdr, [rc]), "differs from the recomputed piece")
        rk = copy.deepcopy([x for x in special if "rk" in x][0])
        rkc = {"box": rk["box"], "rkclip": []}
        expect_fail(lambda: M.verify_tile_records(kern, hdr, [rkc]), "rkclip")
        both = dict(clear[0])
        both["rk"] = M.RANK_CUT_TAG
        expect_fail(lambda: M.verify_tile_records(kern, hdr, [both]), "exactly one of")
        h1 = copy.deepcopy(hdr)
        h1["rank_cut"]["r"] = str(R + F(1, 2 ** 30))
        expect_fail(lambda: M.verify_tile_records(kern, h1, special[:1]), "rank_cut r")
    RESULTS.append("K3 rank-cut tile records accepted; 6 tile mutations rejected by both kernels")


def K4_dyadic_cover():
    o20 = M.load_o20()
    step = (MMAX - MMIN) / 4
    leaves, rk = [], []

    def rec(box, dep):
        st = M.rank_cut_status(box)
        if st == "cut":
            rk.append(box)
            return
        if st == "clear" or dep == 4:
            leaves.append(box)
            return
        i = max(range(2), key=lambda j: box[j][1] - box[j][0])
        a, b = box[i]
        m = (a + b) / 2
        for part in ((a, m), (m, b)):
            nb = list(box)
            nb[i] = part
            rec(tuple(nb), dep + 1)
    for c in itertools.product(range(4), repeat=2):
        rec(tuple((MMIN + k * step, MMIN + (k + 1) * step) for k in c), 0)
    ok(len(rk) > 0, "some dyadic boxes inside the cut")
    ok(o20.covered([list(b) for b in leaves + rk], 2, False), "o20 dyadic coverage with rank-cut leaves")
    ok(not o20.covered([list(b) for b in leaves], 2, False), "o20 dyadic coverage fails without them")
    dom = [((MMIN, MMAX), (MMIN, MMAX))]
    ok(M.exact_cover(dom, leaves + M.cut_pieces(2)), "exact cover with the cut region")
    # c14x covers() with clipped F-domain roots
    c14x = M.load_c14x()
    L1, L2 = singles_open(20, "0101", 1), singles_open(20, "0202", 1)
    clip = M.fdomain_expected([L1, L2], mode="clip")
    ib = sorted(clip)
    ok(c14x.covers(set(ib), 2, 8, 14, ib), "c14x covers() accepts clipped F-domain roots")
    RESULTS.append("K4 dyadic covers (o20: %d rank-cut leaves) and c14x covers with clipped roots" % len(rk))


def K0_refusal():
    for fn in (M.load_o20, M.load_kc, M.load_c14x):
        expect_fail(fn, "refusing to run under python -O")
    RESULTS.append("K0 kernel loaders refuse python -O")


def main():
    P1_constants()
    P2_contains()
    P3_pieces()
    P4_exact_cover()
    P5_fdomain()
    P6_s1()
    P7_header()
    muts = None
    if sys.flags.optimize:
        K0_refusal()
    else:
        K1_points()
        muts = K2_mutations()
        K3_tiles()
        K4_dyadic_cover()
    for r in RESULTS:
        print(r)
    if muts:
        with open(os.path.join(HERE, "test_mutations.json"), "w") as fh:
            json.dump(muts, fh, indent=1)
    print("TESTS PASS (-O)" if sys.flags.optimize else "TESTS PASS")


if __name__ == "__main__":
    main()
