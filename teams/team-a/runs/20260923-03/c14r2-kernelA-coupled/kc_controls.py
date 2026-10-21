"""kc_controls.py -- positive controls on ACTUAL exact configurations of the real structure si 20
(holes (1,1),(2,2)), checked against MY coupled relaxation.

Configuration (exact rationals): 14 axis-parallel closed unit A squares (lower-left corners below),
point-symmetric under (x,y) -> (V-x, V-y); column 0 has a gap (1, 1+g) between rows 0 and 1.
T0 (sign -1) sits in hole (1,1) and pokes STRICTLY past the left end E_L = 0.992125 of its
x-component into that gap; T1 is its point reflection (same sign) in hole (2,2), poking past E_R.
A discrete search (exact arithmetic) picks the first valid (tilt, tip height, depth).
Variant "tr": the transpose of the whole configuration (pokes at B/T ends, signs flipped).
Variant "single": T0 alone.  Variant "noposke": T0 moved right by its depth (no strict poke).

Checked exactly: containment; pairwise interior-disjointness by polygon clipping; the actual cores
lie in the W14 core boxes of kernel A; typing (each fat interval in exactly one live component; cell
and label read off); then the coupled relaxation at point tilts with ALL T squares of the variant:
the true point (T centres + actual core centres) lies in Z; every ch row holds; every disjunction
(tc x 14 cores, pk at valid ends, tt) has an option all of whose rows hold; for each strict poke the
option of the TRUE gap index (read from the actual chords on a line just outside E) holds INCLUDING
its lc/hc rows.  Finally no leaf of any PASS coupled job (kc_out/*/coupled.jsonl, same cells and
signs) contains the configuration's tilts.  Prints KC_CONTROLS PASS/FAIL.
"""
import glob
import gzip
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X          # noqa: E402
import kc_coupled as KC     # noqa: E402
from kc_rowtests import poly, disjoint, inside_box, line_chord, cm   # noqa: E402

V, S, D, GAM = X.V, X.S, X.D, X.GAM
SI = 20
HOLES = [(1, 1), (2, 2)]
G = Fr(6697, 10000)            # column-0 gap between rows 0 and 1 (< gamma)


def a_squares():
    """lower-left corners of the 14 axis-parallel A squares (point-symmetric)."""
    ll = {}
    ll[(0, 0)] = (Fr(0), Fr(0))
    ll[(0, 1)] = (Fr(0), 1 + G)
    ll[(0, 2)] = (Fr(0), 2 + G)
    ll[(0, 3)] = (Fr(0), 3 + G)
    for l, y in ((0, Fr(0)), (1, Fr(6, 5)), (3, Fr(18, 5))):
        ll[(2, l)] = (Fr(12, 5), y)
    for (k, l), (x, y) in list(ll.items()):
        ll[(3 - k, 3 - l)] = (V - 1 - x, V - 1 - y)
    assert len(ll) == 14 and not any(h in ll for h in HOLES)
    return {k: (x + Fr(1, 2), y + Fr(1, 2)) for k, (x, y) in ll.items()}   # centres


def tsquare_from_tip(E, delta, ytip, m, sg):
    c, a = cm(m)
    off = (-(c + a) / 2, (c - a) / 2) if sg > 0 else (-(c + a) / 2, (a - c) / 2)
    return (E - delta - off[0], ytip - off[1])


def transpose_cfg(A, T):
    A2 = {(l, k): (C[1], C[0]) for (k, l), C in A.items()}
    T2 = [((z[1], z[0]), m, -sg) for z, m, sg in T]
    return A2, T2


def valid(A, T):
    polys = [poly(C, Fr(0), 1) for C in A.values()] + [poly(z, m, sg) for z, m, sg in T]
    if not all(inside_box(P) for P in polys):
        return False
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            if not disjoint(polys[i], polys[j]):
                return False
    return True


def search():
    A = a_squares()
    st = X.const_struct(HOLES)
    EL = st.cx[0][0]
    for mnum in range(2600, 5200, 100):          # m = tan(t/2) in [0.26, 0.52)
        m = Fr(mnum, 10000)
        if m > X.MMAX:
            break
        c, a = cm(m)
        for dnum in (5, 10, 20, 40):
            delta = GAM * a * c * Fr(dnum, 1000)
            for ynum in range(1000, 1700, 5):
                ytip = Fr(ynum, 1000)
                z0 = tsquare_from_tip(EL, delta, ytip, m, -1)
                T = [(z0, m, -1), ((V - z0[0], V - z0[1]), m, -1)]
                if valid(A, T):
                    return A, T
    return None, None


def cells_of(st, T, fails, name):
    cells = []
    for z, m, sg in T:
        c, a = cm(m)
        w = c + a
        f = w - GAM * (w * w - 1)
        reg = []
        for comps, zc in ((st.cx, z[0]), (st.cy, z[1])):
            lo, hi = zc - f / 2, zc + f / 2
            hit = [i for i, (e0, e1, bands) in enumerate(comps) if e0 <= lo and hi <= e1]
            if len(hit) != 1:
                fails.append((name, "typing fails for an actual T square"))
                return None
            e0, e1, bands = comps[hit[0]]
            met = [k for k in bands if max(lo, k * S + D) < min(hi, (k + 1) * S)]
            lab = ("B" if len(met) == 2 else str(met[0])) if len(bands) == 2 else "*"
            reg += [hit[0], lab]
        cells.append((reg[0], reg[1], reg[2], reg[3]))
    return cells


def rowval(inst, name, z):
    coef, rhi = inst.row(name)
    return sum(cc[0] * (z[j] - inst.zeta[j]) for j, cc in coef.items()) - rhi


def check_variant(name, A, T, fails, rep):
    st = X.const_struct(HOLES)
    r = {}
    if not valid(A, T):
        fails.append((name, "configuration not admissible"))
        return
    for (k, l), C in A.items():
        cx0, cx1, cy0, cy1 = st.cores[f"{k}{l}"]
        if not (cx0 <= C[0] <= cx1 and cy0 <= C[1] <= cy1):
            fails.append((name, "actual core outside its W14 box", (k, l)))
    cells = cells_of(st, T, fails, name)
    if cells is None:
        return
    r["cells"] = ["".join(str(q) for q in c) for c in cells]
    r["signs"] = [sg for _, _, sg in T]
    r["m"] = [str(m) for _, m, _ in T]
    inst = KC.CInst(st, cells, [[m, m] for _, m, _ in T], [sg for _, _, sg in T])
    z = [q for zz, _, _ in T for q in zz]
    for k in inst.keys:
        kk = (int(k[0]), int(k[1]))
        z += [A[kk][0], A[kk][1]]
    if inst.empty or any(not (inst.lo[j] <= z[j] <= inst.hi[j]) for j in range(len(z))):
        fails.append((name, "true point outside Z"))
        return
    nch = 0
    for ax in ("x", "y"):
        for a in inst.keys:
            for b in inst.keys:
                if a != b:
                    try:
                        v = rowval(inst, f"ch:{ax}:{a}:{b}", z)
                    except AssertionError:
                        continue
                    nch += 1
                    if v > 0:
                        fails.append((name, "ch row violated", ax, a, b))
    r["ch_rows"] = nch
    dn = []
    for q in range(inst.N):
        dn += [f"tc:{q}:{k}" for k in inst.keys]
        dn += [f"pk:{q}:{sd}" for sd in "LRBT" if inst.end(q, sd) is not None]
    dn += [f"tt:{i}:{j}" for i in range(inst.N) for j in range(i + 1, inst.N)]
    for d in dn:
        if not any(all(rowval(inst, rr, z) <= 0 for rr in rows) for rows in inst.options(d).values()):
            fails.append((name, "no option holds", d))
    r["disjunctions"] = len(dn)
    # strict pokes: the option of the TRUE gap index must hold, with its lc/hc rows
    pokes = []
    for q, (zz, m, sg) in enumerate(T):
        c, a = cm(m)
        w = c + a
        PT = poly(zz, m, sg)
        for sd in "LRBT":
            E = inst.end(q, sd)
            if E is None:
                continue
            ax = 0 if sd in "LR" else 1
            zc = zz[ax]
            strict = (zc - w / 2 < E) if sd in "LB" else (zc + w / 2 > E)
            if not strict:
                continue
            cov = inst.covering(q, sd)
            cl = E - Fr(1, 10 ** 9) if sd in "LB" else E + Fr(1, 10 ** 9)
            tch = line_chord(PT, ax, cl)
            achs = sorted(line_chord(poly(C, Fr(0), 1), ax, cl) for C in A.values()
                          if line_chord(poly(C, Fr(0), 1), ax, cl) is not None)
            mt = sum(1 for ch in achs if ch[1] <= tch[0])
            rows = inst.options(f"pk:{q}:{sd}")[f"m{mt}"]
            vals = {rr.split(":")[-1]: float(-rowval(inst, rr, z)) for rr in rows}
            if any(v < 0 for v in vals.values()):
                fails.append((name, "true poke option fails", q, sd, mt, vals))
            if cov is None or not any(rr.endswith(("lc", "hc")) for rr in rows):
                fails.append((name, "no linked rows at a strict poke", q, sd))
            pokes.append({"T": q, "side": sd, "E": str(E), "true_m": mt, "A_chords_on_line": len(achs),
                          "covering": cov, "row_slacks": vals})
    r["strict_pokes"] = pokes
    # no certified coupled leaf may contain this configuration
    hits = []
    for f in glob.glob(os.path.join(HERE, "kc_out", "*", "coupled.jsonl")):
        certs = None
        for line in open(f):
            js = json.loads(line)
            if js["verdict"] != "PASS" or js["si"] != SI or js["level"] != "cpairs":
                continue
            regs = [tuple(x) for x in js["regions"]]
            for i in range(len(T)):
                for j in range(len(T)):
                    if i == j:
                        continue
                    if [tuple(cells[i]), tuple(cells[j])] == regs and [T[i][2], T[j][2]] == js["signs"]:
                        hits.append(js["job"])
        del certs
    r["matching_verified_coupled_jobs"] = hits
    if hits:
        fails.append((name, "a verified coupled job matches an actual configuration", hits))
    rep[name] = r


def main():
    fails, rep = [], {}
    A, T = search()
    if A is None:
        print("KC_CONTROLS FAIL no admissible configuration found by the search")
        return
    rep["_config"] = {"gap_col0": str(G), "T": [[str(q) for q in z] + [str(m), sg] for z, m, sg in T]}
    check_variant("pair_LR", A, T, fails, rep)
    check_variant("single_L", A, T[:1], fails, rep)
    A2, T2 = transpose_cfg(A, T)
    check_variant("pair_BT_transposed", A2, T2, fails, rep)
    c, a = cm(T[0][1])
    delta = T[0][0][0] - T[0][0][0]
    z0 = T[0][0]
    zshift = (z0[0] + (X.GAM * a * c), z0[1])
    Tn = [(zshift, T[0][1], T[0][2])]
    if valid(A, Tn):
        check_variant("single_no_strict_poke", A, Tn, fails, rep)
    json.dump({"report": rep, "fails": fails}, open(os.path.join(HERE, "kc_controls.json"), "w"),
              indent=1, default=str)
    for k, v in rep.items():
        if k.startswith("_"):
            print(k, v)
            continue
        print(k, {kk: vv for kk, vv in v.items() if kk != "strict_pokes"})
        for p in v.get("strict_pokes", []):
            print("   poke", p)
    print("KC_CONTROLS PASS" if not fails else f"KC_CONTROLS FAIL {fails[:5]}")


if __name__ == "__main__":
    main()
