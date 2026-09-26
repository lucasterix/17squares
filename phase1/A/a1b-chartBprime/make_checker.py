"""Builds check_certs_Bprime.py from A1's independent checker (a1_orig/check_certs.py) by explicit, asserted
text replacements (each pattern must occur exactly once).  The resulting checker does NOT import kfield/chart/
cones/moduli code of this directory.  Kept for provenance; the generated file is what is run and hashed."""
import sys
SRC = "a1_orig/check_certs.py"; DST = "check_certs_Bprime.py"
s = open(SRC).read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, old[:120])
    s = s.replace(old, new)


rep('''"""INDEPENDENT checker for the A-M1 zero-cone certificates (chart B) and the E1 data.''',
    '''"""INDEPENDENT checker for the A-M1' zero-cone certificates of the CORRECTED chart B' and the E1 data.
Chart B' = A1's chart B with the two vertex shelf rows y(P_{6,2})>=1, y(P_{6,3})>=1 replaced by the single
MIDPOINT shelf row y(M_6) - 1 = y_6 - cos(th_6)/2 - 1 >= 0 (M_6 = a_6 - v_6/2; A4 Lemma 5.1).
Generated from a1-exact-cones/check_certs.py by make_checker.py (asserted replacements).''')
rep('''Usage: check_certs.py [e1_exact.json] [certs_B.json] [cones_extra.json]"""''',
    '''Usage: check_certs_Bprime.py [e1_exact.json] [certs_Bprime.json] [cones_extra_Bprime.json] [moduli_Bprime.json]
       [rows_exact_Bprime.json] [a1_orig/certs_B.json]"""''')
rep('CERTF = sys.argv[2] if len(sys.argv) > 2 else "certs_B.json"', 'CERTF = sys.argv[2] if len(sys.argv) > 2 else "certs_Bprime.json"')
rep('EXTRAF = sys.argv[3] if len(sys.argv) > 3 else "cones_extra.json"', 'EXTRAF = sys.argv[3] if len(sys.argv) > 3 else "cones_extra_Bprime.json"')
# ---- row values: add the midpoint row (own formula M_6 = a_6 - v_6/2, v = (-S, C)) ----
rep('''    if t == "shelf":
        return ksub(VERT[(spec[1], spec[2])][1], kconst(1))
    raise ValueError(spec)''',
    '''    if t == "shelf":
        return ksub(VERT[(spec[1], spec[2])][1], kconst(1))
    if t == "shelfmid":
        return ksub(MID(spec[1])[1], kconst(1))
    raise ValueError(spec)


def MID(i):
    """own midpoint of edge 3 of square i: a_i - v_i/2 with v_i = (-S, C), i.e. (x + S/2, y - C/2)"""
    X, Y, C, S = SQ[i]
    return (kadd(X, kscal(S, H)), ksub(Y, kscal(C, H)))''')
rep('''SHF = [("shelf", 6, 2), ("shelf", 6, 3)]
for s in STR:
    check(kzero(lineval(s[1], s[2], s[3], s[4], mpq(3, 2))), "strut row %s vanishes at E1" % (s,))
for s in SHF:
    check(kzero(ksub(VERT[(6, s[2])][1], kconst(1))), "shelf row %s vanishes at E1" % (s,))''',
    '''SHF = [("shelfmid", 6)]
for s in STR:
    check(kzero(lineval(s[1], s[2], s[3], s[4], mpq(3, 2))), "strut row %s vanishes at E1" % (s,))
check(kzero(rowval(("shelfmid", 6))), "midpoint shelf row y6 - cos(th6)/2 - 1 vanishes at E1")
check(kzero(ksub(MID(6)[1], kscal(kadd(VERT[(6, 2)][1], VERT[(6, 3)][1]), H))) and
      kzero(ksub(MID(6)[0], kscal(kadd(VERT[(6, 2)][0], VERT[(6, 3)][0]), H))),
      "own M_6 = a_6 - v_6/2 equals (P_{6,2} + P_{6,3})/2 (midpoint of edge 3)")
check(kzero(SQ[6][3]) and kzero(ksub(SQ[6][2], kconst(1))) and kzero(ksub(SQ[6][1], kconst(mpq(3, 2)))),
      "square 6 axis-parallel at height 3/2 in E1")''')
# ---- gradient of the midpoint row ----
rep('''    elif t == "shelf":
        _, i, k = spec
        Px, Py = VERT[(i, k)]
        put(i, "y", kconst(1)); put(i, "t", ksub(Px, SQ[i][0]))
    g = {kk: v for kk, v in g.items() if not kzero(v)}
    return g, dL''',
    '''    elif t == "shelf":
        _, i, k = spec
        Px, Py = VERT[(i, k)]
        put(i, "y", kconst(1)); put(i, "t", ksub(Px, SQ[i][0]))
    elif t == "shelfmid":
        # g = y_i - cos(th_i)/2 - 1:  dg/dy_i = 1,  dg/dth_i = sin(th_i)/2 = x(M_i) - x_i
        _, i = spec
        put(i, "y", kconst(1)); put(i, "t", kscal(SQ[i][3], mpq(1, 2)))
    g = {kk: v for kk, v in g.items() if not kzero(v)}
    return g, dL''')
rep('''    return ("shelf", int(f[1]), int(f[2]))''',
    '''    if f[0] == "shelfmid":
        return ("shelfmid", int(f[1]))
    return ("shelf", int(f[1]), int(f[2]))''')
rep('''check(C["chart"] == "B", "certificate file is for chart B")''', '''check(C["chart"] == "Bp", "certificate file is for chart B' (Bp)")
check(all(("shelfmid:6" in b["rows"]) and not any(r_.startswith("shelf:") for r_ in b["rows"]) for b in C["branches"]),
      "every certificate uses the midpoint shelf row and no vertex shelf row")''')
rep('''MODF = sys.argv[4] if len(sys.argv) > 4 else "moduli_B.json"''', '''MODF = sys.argv[4] if len(sys.argv) > 4 else "moduli_Bprime.json"''')
rep('''    kap = Fraction(MOD["kappa_B_lower"][0]); cB = Fraction(MOD["c_B_lower"][0])''',
    '''    check(MOD["chart"] == "Bp", "moduli file is for chart B'")
    kap = Fraction(MOD["kappa_Bprime_lower"][0]); cB = Fraction(MOD["c_Bprime_lower"][0])''')
rep('''    print("moduli: faces checked %d, passed %d; branches %d/%d; kappa_B >= %s, c_B >= %s (fixed side / side growth, sup-norm)"''',
    '''    print("moduli: faces checked %d, passed %d; branches %d/%d; kappa_B' >= %s, c_B' >= %s (fixed side / side growth, sup-norm)"''')
rep('''ROWSF = "rows_exact.json"''', '''ROWSF = sys.argv[5] if len(sys.argv) > 5 else "rows_exact_Bprime.json"''')
rep('''    elif t == "shelf":
        _, i, k = spec
        Py = VERT[(i, k)][1]
        put((i, "t"), (i, "t"), kneg(ksub(Py, SQ[i][1])))
    return {kk: v for kk, v in H.items() if not kzero(v)}''',
    '''    elif t == "shelf":
        _, i, k = spec
        Py = VERT[(i, k)][1]
        put((i, "t"), (i, "t"), kneg(ksub(Py, SQ[i][1])))
    elif t == "shelfmid":
        # d2/dth2 (y_i - cos(th_i)/2) = cos(th_i)/2
        _, i = spec
        put((i, "t"), (i, "t"), kscal(SQ[i][2], mpq(1, 2)))
    return {kk: v for kk, v in H.items() if not kzero(v)}''')
rep('''if RX is not None:
    nrx = nrx_ok = 0''', '''RX_BAD = []
if RX is not None:
    check(RX.get("chart") == "Bp", "rows file is for chart B'")
    own_rowset = {spec_to for mem in groups.values() for rw in mem for spec_to in rw}
    check(set(RX["rows"]) == {":".join(str(x) for x in r_) for r_ in own_rowset} and len(RX["rows"]) == 63,
          "rows file lists exactly the 63 rows of the own chart-B' enumeration")
    nrx = nrx_ok = 0''')
rep('''    print("exported rows (rows_exact.json): %d / %d agree exactly with own value/gradient/Hessian" % (nrx_ok, nrx))''',
    '''    print("exported rows (rows_exact_Bprime.json): %d / %d agree exactly with own value/gradient/Hessian" % (nrx_ok, nrx))
    check(nrx == nrx_ok == 63, "rows file: all 63 rows verified")
    # own second-order distinctness count (gradients + own Hessians) over all raw selections
    def sig2(rows):
        out = []
        for r in rows:
            g, dL = G(r)
            h = own_hess(r)
            out.append(((dL,) + tuple(sorted((kk, tuple(str(x) for x in v)) for kk, v in g.items())),
                        tuple(sorted((kk, tuple(str(x) for x in v)) for kk, v in h.items()))))
        return tuple(sorted(out))
    s2set = {sig2(rw) for mem in groups.values() for rw in mem}
    print("own second-order distinct branches: %d (first-order classes %d, raw %d)" % (len(s2set), len(groups), nraw))
    check(len(s2set) == 128 and len(groups) == 32 and nraw == 128, "branch counts 128 raw / 32 first-order / 128 second-order (own)")


def rows_entry_ok(sp_s, dat):
    sp = parse_spec(sp_s)
    g, dL = G(sp)
    g_own = {"%d:%s" % kk: v for kk, v in g.items()}
    g_st = {kk: kparse(v) for kk, v in dat["grad"].items()}
    okg = set(g_own) == set(g_st) and all(kzero(ksub(g_own[kk], g_st[kk])) for kk in g_st) and dL == dat["dL"]
    h_own = {"%d:%s|%d:%s" % (a[0], a[1], b[0], b[1]): v for (a, b), v in own_hess(sp).items()}
    h_st = {kk: kparse(v) for kk, v in dat["hess"].items()}
    okh = set(h_own) == set(h_st) and all(kzero(ksub(h_own[kk], h_st[kk])) for kk in h_st)
    return okg and okh and kzero(rowval(sp))''')
# ---- negative control: midpoint shelf row removed ----
rep('''# NC3 a shelf row removed
ix = rows0.index(("shelf", 6, 2))
NC.append(("shelf row removed", verify_branch(rows0[:ix] + rows0[ix + 1:], lam0[:ix] + lam0[ix + 1:], [b if b < ix else b - 1 for b in b0["basis"] if b != ix])[0]))''',
    '''# NC3 the midpoint shelf row removed (with its multiplier)
ix = rows0.index(("shelfmid", 6))
NC.append(("midpoint shelf row removed", verify_branch(rows0[:ix] + rows0[ix + 1:], lam0[:ix] + lam0[ix + 1:], [b if b < ix else b - 1 for b in b0["basis"] if b != ix])[0]))
# NC3b the midpoint row replaced by the REFUTED vertex row shelf:6:2 (same multiplier): gradient differs -> must fail
rowsV = list(rows0); rowsV[ix] = ("shelf", 6, 2)
NC.append(("midpoint row replaced by vertex row shelf:6:2", verify_branch(rowsV, lam0, b0["basis"])[0]))
rowsV = list(rows0); rowsV[ix] = ("shelf", 6, 3)
NC.append(("midpoint row replaced by vertex row shelf:6:3", verify_branch(rowsV, lam0, b0["basis"])[0]))''')
rep('''        removed = {"B-noS4": {("strut", 8, 3, 16, 1)}, "B-noS13": {("strut", 3, 3, 12, 1)},
                   "B-noshelf": {("shelf", 6, 2), ("shelf", 6, 3)}}[name]''',
    '''        removed = {"Bp-noS4": {("strut", 8, 3, 16, 1)}, "Bp-noS13": {("strut", 3, 3, 12, 1)},
                   "Bp-noshelf": {("shelfmid", 6)}}[name]''')
# ---- replace the chart-A block by the info charts (single vertex shelf row instead of midpoint row) ----
i0 = s.index("    # chart A: cone = ray {s e_x2, s >= 0}")
i1 = s.index('''    check(nA == nA_ok == 32, "chart A: all 32 distinct branches certified (cone = ray e_x2)")''')
i1 = i1 + len('''    check(nA == nA_ok == 32, "chart A: all 32 distinct branches certified (cone = ray e_x2)")''')
info_block = '''    # info charts: midpoint row replaced by ONE vertex row -> exact nonzero direction (verified, informational)
    INFO = {}
    for ent in X.get("info_single_vertex", []):
        name = ent["chart"]
        vrow = {"Bp-v2only": ("shelf", 6, 2), "Bp-v3only": ("shelf", 6, 3)}[name]
        rowsC = [parse_spec(sp) for sp in ent["rows"]]
        okrows = any(sorted(rowsC) == sorted([r for r in rw if r != ("shelfmid", 6)] + [vrow]) for mem in groups.values() for rw in mem)
        vv = {(int(k_.split(":")[0]), k_.split(":")[1]): kparse(val) for k_, val in ent["direction"].items()}
        okdir = any(not kzero(v) for v in vv.values())
        for r in rowsC:
            g, _ = G(r)
            tot = kconst(0)
            for kk, v in g.items():
                if kk in vv:
                    tot = kadd(tot, kmul(v, vv[kk]))
            if ksign(tot) < 0:
                okdir = False
        INFO[name] = INFO.get(name, 0) + (okdir and okrows)
    for name in sorted(INFO):
        print("info chart %-10s (midpoint row -> single vertex row): exact nonzero cone direction verified in %d branches" % (name, INFO[name]))
    check(all(INFO.get(nm, 0) == 32 for nm in ("Bp-v2only", "Bp-v3only")), "info charts: single vertex shelf row gives a nonzero cone in 32/32 branches (each)")'''
s = s[:i0] + info_block + s[i1:]
rep('''    entC = [e for e in b0m["C"] if e["type"] == "C" and e["face"] == [VARS.index((7, "t")), 1]][0]
    NC.append(("side-growth bound at th7+ claimed 0.0135 (> true 0.0134820...)", verify_face(rows0m, entC, mpq(135, 10000))))''',
    '''    entC = [e for e in b0m["C"] if e["type"] == "C" and e["face"] == [VARS.index((7, "t")), 1]][0]
    NC.append(("side-growth bound at th7+ claimed 0.0135 (> true 0.0134820...)", verify_face(rows0m, entC, mpq(135, 10000))))
    NC.append(("kappa bound at th7+ claimed 0.00277 (> true 0.0027674910...)",
               verify_face(rows0m, [e for e in b0m["K"] if e["face"] == [VARS.index((7, "t")), 1]][0], mpq(277, 100000))))
if RX is not None:
    # tampered exported Hessian of the midpoint row (1/2 -> -1/2) and exported vertex-row gradient under the midpoint name
    dT = json.loads(json.dumps(RX["rows"]["shelfmid:6"])); dT["hess"]["6:t|6:t"] = ["-1/2"]
    NC.append(("rows file: midpoint Hessian tampered to -1/2", rows_entry_ok("shelfmid:6", dT)))
    dV = json.loads(json.dumps(RX["rows"]["shelfmid:6"])); dV["grad"]["6:t"] = ["-1/2"]
    NC.append(("rows file: vertex-row gradient (dy6 - dth6/2) stored under shelfmid:6", rows_entry_ok("shelfmid:6", dV)))
# A1's vertex-shelf stresses transplanted to B' (lam_mid := lam_62 + lam_63): valid only if lam_62 = lam_63.
A1F = sys.argv[6] if len(sys.argv) > 6 else "a1_orig/certs_B.json"
try:
    A1C = json.load(open(A1F))
except FileNotFoundError:
    A1C = None
if A1C is not None:
    ntr = nacc = neq = nincons = 0
    for b in A1C["branches"]:
        rowsA1 = [parse_spec(x) for x in b["rows"]]
        lamA1 = [kparse(x) for x in b["lam"]]
        i2, i3 = rowsA1.index(("shelf", 6, 2)), rowsA1.index(("shelf", 6, 3))
        rowsT = [r for n_, r in enumerate(rowsA1) if n_ not in (i3,)]
        lamT = [lm for n_, lm in enumerate(lamA1) if n_ not in (i3,)]
        j2 = rowsT.index(("shelf", 6, 2)); rowsT[j2] = ("shelfmid", 6); lamT[j2] = kadd(lamA1[i2], lamA1[i3])
        # the stored basis refers to chart-B rows; use it only for the equilibrium/positivity part (basis check skipped)
        tot = {}
        for r, lm in zip(rowsT, lamT):
            g, _ = G(r)
            for kk, v in g.items():
                tot[kk] = kadd(tot[kk], kmul(v, lm)) if kk in tot else kmul(v, lm)
        acc_ = all(kzero(v) for v in tot.values())
        eq62 = kzero(ksub(lamA1[i2], lamA1[i3]))
        ntr += 1; nacc += acc_; neq += eq62
        # mathematically: equilibrium of the transplant holds iff lam_62 = lam_63 (th6 column changes by (lam_62-lam_63)/2)
        if acc_ != eq62:
            nincons += 1
    print("A1 vertex-shelf stresses transplanted to B' (lam_mid = lam_62 + lam_63): equilibrium holds in %d / %d; "
          "lam_62 = lam_63 in %d / %d; inconsistent verdicts %d" % (nacc, ntr, neq, ntr, nincons))
    NC.append(("A1 vertex-shelf stress transplanted to B' where lam_62 != lam_63", nincons > 0 or (nacc > neq)))''')
# deterministic root finding mod p (A1's checker used an unseeded random split; any root is valid, seeding only
# makes the log reproducible)
rep("""            import random
            aa = random.randrange(p)""", """            aa = _RNG.randrange(p)""")
rep("""import gmpy2
from gmpy2 import mpq, mpz""", """import gmpy2
from gmpy2 import mpq, mpz
import random as _random
_RNG = _random.Random(20260925)""")
open(DST, "w").write(s)
print("wrote", DST, len(s.splitlines()), "lines")
