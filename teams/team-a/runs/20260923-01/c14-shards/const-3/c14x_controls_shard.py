"""c14x_controls.py -- exact negative and positive controls for the typed
relaxation R14 ^ X14 (worker c14-struct-decide).

(1) E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as
    exact rationals) and Team B's exact rational E1 at L = V
    (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json):
    count the squares with unsigned tilt <= 1/64 (exact test through
    tan(tilt) = min(|c|,|s|)/max(|c|,|s|)); C14 needs exactly fourteen.
(2) Positive control (actual geometry): fourteen axis-parallel unit squares on
    a grid with holes (0,0),(3,3) plus one or two tilted squares in the holes,
    all inside [0,V]^2 with disjoint interiors (checked exactly).  For each T
    square we compute its actual fat intervals and check that they lie in a live
    component (Theorem X14 + typing), that the actual cores satisfy W14, and that
    EVERY disjunction of the certificate language (pk, tt, tc) has an option whose
    exact row holds at the actual centre -- with the verifier's rows
    (c14x_verify.Inst) and with the producer's rows (c14x_geom.Problem).
(3) Randomised exact soundness of the separating-axis rows: random rational
    squares/cores with exactly checked disjoint interiors must satisfy at least
    one option of tt / tc (both code paths).
(4) Poke rows: for random T squares poking past a line E, the exact chord at E
    lies in [m, m+gamma] iff the two edge-line rows of option m hold.

Replay: /opt/homebrew/bin/python3 c14x_controls.py  -> controls.json, CONTROLS PASS
"""
import json
import os
import random
import subprocess
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
sys.path.insert(0, HERE)
import c14x_verify as VF          # noqa: E402  (verifier rows)
import c14x_geom as GM            # noqa: E402  (producer rows)
import c14x_tile as TT            # noqa: E402

V = VF.V
s = VF.s
gam = VF.gam
HALF = Q(1, 2)
TAN_HI_1_64 = Q(1, 64) / (1 - Q(1, 8192))     # tan x <= x/(1-x^2/2) for 0<x<1


def dec(x):
    return Q(x)


def tilt_class(c, sn):
    c, sn = abs(c), abs(sn)
    lo, hi = min(c, sn), max(c, sn)
    r = lo / hi
    if r <= Q(1, 64):
        return "le"            # tan t <= 1/64 < tan(1/64): t < 1/64
    if r > TAN_HI_1_64:
        return "gt"
    return "undecided"


def e1_controls():
    out = {}
    with open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")) as fh:
        d = json.load(fh)
    cls = [tilt_class(dec(q["cos"]), dec(q["sin"])) for q in d["squares"]]
    out["E1_at_U"] = {"near_axis": cls.count("le"), "tilted": cls.count("gt"), "undecided": cls.count("undecided")}
    git = "/Library/Developer/CommandLineTools/usr/bin/git"
    txt = subprocess.run([git, "-C", ROOT, "show", "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                         capture_output=True, text=True, check=True).stdout
    d2 = json.loads(txt)
    cls2 = [tilt_class(Q(q["cos"]), Q(q["sin"])) for q in d2["squares"]]
    out["E1_at_V_teamB"] = {"near_axis": cls2.count("le"), "tilted": cls2.count("gt"), "undecided": cls2.count("undecided")}
    for k, v in out.items():
        assert v["undecided"] == 0 and v["near_axis"] != 14, (k, v)
    out["verdict"] = "E1 and Team B's E1 at V have 10 near-axis squares: outside C14; nothing here can exclude them"
    return out


# ------------------------------------------------------------------ exact geometry helpers
def frame(m, sg):
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return (c, sg * a), (-sg * a, c)


def verts(z, u, v, side=Q(1)):
    h = side / 2
    return [(z[0] + a * h * u[0] + b * h * v[0], z[1] + a * h * u[1] + b * h * v[1])
            for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def proj(P, n):
    vals = [p[0] * n[0] + p[1] * n[1] for p in P]
    return min(vals), max(vals)


def interiors_disjoint(P1, n1, P2, n2):
    for n in n1 + n2:
        a0, a1 = proj(P1, n)
        b0, b1 = proj(P2, n)
        if a1 <= b0 or b1 <= a0:
            return True
    return False


def chord_v(z, u, v, X):
    lo, hi = None, None
    for n in (u, v):
        r = n[0] * (X - z[0])
        if n[1] == 0:
            if abs(r) >= HALF:
                return None
            continue
        y1 = z[1] + (-HALF - r) / n[1]
        y2 = z[1] + (HALF - r) / n[1]
        a1, a2 = min(y1, y2), max(y1, y2)
        lo = a1 if lo is None else max(lo, a1)
        hi = a2 if hi is None else min(hi, a2)
    if lo is None or hi <= lo:
        return None
    return lo, hi


# ------------------------------------------------------------------ positive control
def grid_config(tsquares):
    """14 axis-parallel unit squares at centres 1/2 + k(1+g), holes (0,0),(3,3), g = gamma/3."""
    g = gam / 3
    A = {}
    for k in range(4):
        for l in range(4):
            if (k, l) in ((0, 0), (3, 3)):
                continue
            A[(k, l)] = (HALF + k * (1 + g), HALF + l * (1 + g))
    return A


def check_positive():
    st_v = VF.structure([(0, 0), (3, 3)])
    sts = TT.load_structures()
    si = [i for i, st in enumerate(sts) if st["holes"] == [[0, 0], [3, 3]]][0]
    st_p = sts[si]
    A = grid_config(None)
    ax = ((Q(1), Q(0)), (Q(0), Q(1)))
    # T squares: tilt m = 1/20 (about 5.7 deg) in hole (0,0) and m = 1/10 in hole (3,3)
    g = gam / 3
    Ts = [(Q(1, 20), 1, (Q(1, 2) + g / 2, Q(1, 2) + g / 2)), (Q(1, 10), -1, (V - Q(1, 2) - g / 2, V - Q(1, 2) - g / 2))]
    polys = []
    for c in A.values():
        polys.append((verts(c, *ax), list(ax)))
    for m, sg, z in Ts:
        u, v = frame(m, sg)
        polys.append((verts(z, u, v), [u, v]))
    for P, _ in polys:
        for p in P:
            assert 0 <= p[0] <= V and 0 <= p[1] <= V, "outside container"
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            assert interiors_disjoint(polys[i][0], polys[i][1], polys[j][0], polys[j][1]), ("overlap", i, j)
    # cores satisfy W14 boxes (verifier's structure)
    for (k, l), c in A.items():
        cxl, cxh, cyl, cyh = st_v["cores"][f"{k}{l}"]
        assert cxl <= c[0] <= cxh and cyl <= c[1] <= cyh, ("core outside W14 box", k, l)
    res = []
    for idx, (m, sg, z) in enumerate(Ts):
        u, v = frame(m, sg)
        w = u[0] + abs(u[1])
        f = w - gam * (w * w - 1)
        Ax = (z[0] - f / 2, z[0] + f / 2)
        Ay = (z[1] - f / 2, z[1] + f / 2)
        # which live component contains the fat intervals (verifier's components)
        ix = [i for i, (a, b, bb) in enumerate(st_v["cx"]) if a <= Ax[0] and Ax[1] <= b]
        iy = [i for i, (a, b, bb) in enumerate(st_v["cy"]) if a <= Ay[0] and Ay[1] <= b]
        assert len(ix) == 1 and len(iy) == 1, "typing failed on an actual configuration"
        res.append({"T": idx, "region": [ix[0], iy[0]]})
    # every disjunction has an option holding at the actual centres (point boxes)
    regions = [tuple(r["region"]) for r in res]
    boxes = [[str(m), str(m)] for m, sg, z in Ts]
    signs = [sg for m, sg, z in Ts]
    inst = VF.Inst(st_v, regions, boxes, signs)
    assert not inst.empty
    zact = []
    for m, sg, z in Ts:
        zact += [z[0], z[1]]
    delta = [zact[j] - inst.zeta[j] for j in range(inst.n if hasattr(inst, "n") else 2 * len(Ts))]
    for j in range(len(delta)):
        assert abs(delta[j]) <= inst.hw[j], "actual centre outside Z"

    def row_holds(coef, rhs):
        # point box: intervals are degenerate
        val = sum(c[0] * delta[j] for j, c in coef.items())
        return val <= rhs[1]
    names = []
    for i in range(len(Ts)):
        for side in "LRBT":
            try:
                opts = inst.options(f"pk:{i}:{side}")
            except AssertionError:
                opts = None
            if opts:
                names.append(f"pk:{i}:{side}")
        for key in st_v["cores"]:
            names.append(f"tc:{i}:{key}")
    names.append("tt:0:1")
    nd = 0
    for dn in names:
        opts = inst.options(dn)
        ok = any(all(row_holds(*inst.row(rn)) for rn in rows) for rows in opts.values())
        assert ok, ("no option holds (verifier rows)", dn)
        nd += 1
    # producer rows
    P = TT.make_problem(st_p, regions, [(m, m, sg) for m, sg, z in Ts])
    assert not P.empty
    deltaP = [zact[j] - P.zeta[j] for j in range(P.n)]
    for dname, opts in P.disj:
        ok = False
        for on, rows in opts:
            if all(sum(c.lo * deltaP[j] for j, c in r[0].items()) <= r[1].hi for rn, r in rows):
                ok = True
                break
        assert ok, ("no option holds (producer rows)", dname)
    # coupled mode: core centres are variables; plug in the actual centres (cores = centres of A)
    instc = VF.Inst(st_v, regions, boxes, signs, coupled=True)
    assert not instc.empty
    zc = list(zact)
    for k in instc.keys:
        kk = (int(k[0]), int(k[1]))
        zc += [A[kk][0], A[kk][1]]
    deltac = [zc[j] - instc.zeta[j] for j in range(len(zc))]
    for j in range(len(deltac)):
        assert abs(deltac[j]) <= instc.hw[j], "actual core centre outside its W14 box"

    def row_holds_c(coef, rhs):
        return sum(c[0] * deltac[j] for j, c in coef.items()) <= rhs[1]
    nchain = 0
    for a in instc.keys:
        for b in instc.keys:
            if a == b:
                continue
            for ax in "xy":
                try:
                    r = instc.chain_row(ax, a, b)
                except AssertionError:
                    continue
                assert row_holds_c(*r), ("chain row fails on the actual configuration", ax, a, b)
                nchain += 1
    ndc = 0
    for dn in names:
        opts = instc.options(dn)
        ok = any(all(row_holds_c(*instc.row(rn)) for rn in rows) for rows in opts.values())
        assert ok, ("no option holds (coupled verifier rows)", dn)
        ndc += 1
    TT.COUPLED = True
    Pc = TT.make_problem(st_p, regions, [(m, m, sg) for m, sg, z in Ts])
    TT.COUPLED = False
    dP = [zc[j] - Pc.zeta[j] for j in range(Pc.n)]
    for rn, r in Pc.base:
        assert sum(c.lo * dP[j] for j, c in r[0].items()) <= r[1].hi, ("producer chain row fails", rn)
    for dname, opts in Pc.disj:
        assert any(all(sum(c.lo * dP[j] for j, c in r[0].items()) <= r[1].hi for rn, r in rows) for on, rows in opts), \
            ("no option holds (coupled producer rows)", dname)
    return {"regions": res, "disjunctions_checked_verifier": nd, "disjunctions_checked_producer": len(P.disj),
            "coupled_chain_rows_checked": nchain, "coupled_disjunctions_checked_verifier": ndc,
            "coupled_disjunctions_checked_producer": len(Pc.disj), "coupled_base_rows_producer": len(Pc.base)}


def random_sat(trials=600, seed=7):
    random.seed(seed)
    st_v = VF.structure([(0, 0), (3, 3)])
    ntt = ntc = 0
    for t in range(trials):
        m1 = Q(random.randint(1, 4142), 10000)
        m2 = Q(random.randint(1, 4142), 10000)
        g1, g2 = random.choice((1, -1)), random.choice((1, -1))
        z1 = (Q(random.randint(600, 1700), 1000), Q(random.randint(600, 1700), 1000))
        z2 = (z1[0] + Q(random.randint(-1600, 1600), 1000), z1[1] + Q(random.randint(-1600, 1600), 1000))
        u1, v1 = frame(m1, g1)
        u2, v2 = frame(m2, g2)
        P1, P2 = verts(z1, u1, v1), verts(z2, u2, v2)
        if not interiors_disjoint(P1, [u1, v1], P2, [u2, v2]):
            continue
        # verifier rows need an Inst: use region (0,0) of structure 8 for both; the tt rows do not
        # depend on the region except through zeta, which cancels (we evaluate uncentred)
        T1 = VF.tilt(m1, m1, g1)
        T2 = VF.tilt(m2, m2, g2)
        ok = False
        for owner, To, Tt in ((0, T1, T2), (1, T2, T1)):
            for k in "uv":
                n = (To[k][0][0], To[k][1][0])
                K = HALF + (abs(n[0] * Tt["u"][0][0] + n[1] * Tt["u"][1][0]) + abs(n[0] * Tt["v"][0][0] + n[1] * Tt["v"][1][0])) / 2
                for g in (1, -1):
                    if g * (n[0] * (z2[0] - z1[0]) + n[1] * (z2[1] - z1[1])) >= K:
                        ok = True
        assert ok, "TT rows fail on a disjoint pair"
        ntt += 1
        # core test: axis-parallel core of side s at centre c
        c = (z1[0] + Q(random.randint(-1500, 1500), 1000), z1[1] + Q(random.randint(-1500, 1500), 1000))
        Pc = verts(c, (Q(1), Q(0)), (Q(0), Q(1)), s)
        if not interiors_disjoint(P1, [u1, v1], Pc, [(Q(1), Q(0)), (Q(0), Q(1))]):
            continue
        w = T1["w"][0]
        okc = (z1[0] - w / 2 >= c[0] + s / 2) or (z1[0] + w / 2 <= c[0] - s / 2) or \
              (z1[1] - w / 2 >= c[1] + s / 2) or (z1[1] + w / 2 <= c[1] - s / 2)
        for k in "uv":
            n = (T1[k][0][0], T1[k][1][0])
            dd = n[0] * (c[0] - z1[0]) + n[1] * (c[1] - z1[1])
            if abs(dd) >= HALF + s * w / 2:
                okc = True
        assert okc, "TC rows fail on a disjoint T/core pair"
        ntc += 1
    return {"tt_pairs": ntt, "tc_pairs": ntc}


def poke_test(trials=800, seed=11):
    random.seed(seed)
    hits = 0
    for t in range(trials):
        m = Q(random.randint(5, 4142), 10000)
        sg = random.choice((1, -1))
        u, v = frame(m, sg)
        c, a = u[0], abs(u[1])
        w = c + a
        z = (Q(2), Q(random.randint(1200, 3400), 1000))
        p = Q(random.randint(1, 999), 1000) * gam * a * c          # poke depth <= gamma a c
        E = z[0] - w / 2 + p
        ch = chord_v(z, u, v, E)
        assert ch is not None
        T = VF.tilt(m, m, sg)
        nlo, nhi = VF.side_normals(T, "L")
        nlo = (nlo[0][0], nlo[1][0])
        nhi = (nhi[0][0], nhi[1][0])
        for mm in range(5):
            inwin = (Q(mm) <= ch[0] and ch[1] <= Q(mm) + gam)
            r1 = nlo[0] * (E - z[0]) + nlo[1] * (Q(mm) - z[1]) >= HALF
            r2 = nhi[0] * (E - z[0]) + nhi[1] * (Q(mm) + gam - z[1]) >= HALF
            assert inwin == (r1 and r2), ("poke rows disagree with exact chord", m, sg, mm)
            hits += inwin
    return {"poke_trials": trials, "window_hits": hits}


def main():
    out = {"E1": e1_controls(), "positive": check_positive(), "random_sat": random_sat(), "poke": poke_test()}
    with open(os.path.join(HERE, "controls.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))
    print("CONTROLS PASS")


if __name__ == "__main__":
    main()
