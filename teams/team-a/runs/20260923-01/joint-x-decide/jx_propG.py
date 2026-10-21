"""jx_propG.py -- exact consistency checks of Proposition G' and of the component table
(JX.md sections 2 and 3.4) against the W3/W4 recursion implemented in jx_geom.py.

These are finite checks on rational grids (the proofs are in JX.md); they guard the
formulas used by jx_lp.py / jx_verify.py against transcription errors.

(1) Prop G': for every nondecreasing kappa (values 0..3, skips allowed, <= 3 jumps) with
    breakpoints on the grid d + (s-d) i/NG, and k = 1,2,3:
      kappa(s^-) >= k  ->  (ks, ks + iota + (k-1) delta0) subset X_4
      kappa(s^-) <= k-1 -> (ks + d - iota - (3-k) delta0, ks + d) subset X_4.
(2) Component table: for each column type and every grid jump b, the two adjacent
    intervals listed in JX.md 3.4 are contained in X_4 (computed by the recursion).
Both scales (s and s').

Replay: /opt/homebrew/bin/python3 jx_propG.py    (expected last line: PROPG PASS)
"""
import itertools, json, os
from fractions import Fraction as Fr
import jx_geom as G

HERE = os.path.dirname(os.path.abspath(__file__))


def contained(iv, sets):
    return G.minus([iv], sets) == []


def kappas(sc, NG):
    grid = [sc.d + (sc.s - sc.d) * Fr(i, NG) for i in range(1, NG)]
    out = []
    for npieces in range(1, 5):
        for vals in itertools.combinations(range(4), npieces):
            for cuts in itertools.combinations(grid, npieces - 1):
                pts = [sc.d] + list(cuts) + [sc.s]
                out.append([(pts[i], pts[i + 1], vals[i]) for i in range(npieces)])
    return out


def check_propG(sc, NG):
    n = bad = 0
    fails = []
    for pieces in kappas(sc, NG):
        X3, X4, _ = G.X_sets(sc, pieces)
        last = pieces[-1][2]
        for k in (1, 2, 3):
            n += 1
            if last >= k:
                iv = (k * sc.s, k * sc.s + sc.iota + (k - 1) * sc.delta0)
            else:
                iv = (k * sc.s + sc.d - sc.iota - (3 - k) * sc.delta0, k * sc.s + sc.d)
            if not contained(iv, X4):
                bad += 1
                if len(fails) < 5:
                    fails.append({"kappa": [(str(a), str(b), v) for a, b, v in pieces], "k": k})
    return n, bad, fails


def table_intervals(sc, ct, b):
    s, d, io, de = sc.s, sc.d, sc.iota, sc.delta0
    EL = lambda k: k * s + io + (k - 1) * de
    ER = lambda k: (k + 1) * s + d - io - (2 - k) * de
    P = G.full_row_bounds(sc)                  # (P^-_k, P^+_k)
    out = []
    for k in range(4):
        if ct == f"C{k}" or ct == f"C{k}c":
            if k >= 1:
                out.append(((k - 1) * s + d, EL(k)))
            if k <= 2:
                out.append((ER(k), (k + 2) * s))
    for k in (1, 2):
        if ct == f"C{k}i":
            out += [((k - 1) * s + d, EL(k)), (k * s + b, (k + 1) * s)]
        if ct == f"C{k}f":
            out += [(max((k - 1) * s + b, P[k][1]), k * s + b), (ER(k), (k + 2) * s)]
    return out


def kappa_for(sc, ct, b, nxt):
    """representative kappa for a type (nxt: value after the jump for Cki / before for Ckf)."""
    k = int(ct[1])
    if ct.endswith("c") or ct in ("C0", "C3"):
        return [(sc.d, sc.s, k)]
    if ct.endswith("i"):
        return [(sc.d, b, k), (b, sc.s, nxt)]
    return [(sc.d, b, nxt), (b, sc.s, k)]


def check_table(sc, NG):
    n = bad = 0
    fails = []
    grid = [sc.d + (sc.s - sc.d) * Fr(i, NG) for i in range(1, NG)]
    for ct in ["C0", "C1c", "C2c", "C3", "C1i", "C1f", "C2i", "C2f"]:
        k = int(ct[1])
        if ct[-1] == "i":
            nexts = [v for v in range(k + 1, 4)]
        elif ct[-1] == "f":
            nexts = [v for v in range(0, k)]
        else:
            nexts = [None]
        for b in (grid if ct[-1] in "if" else [None]):
            for nx in nexts:
                pieces = kappa_for(sc, ct, b, nx)
                _, X4, _ = G.X_sets(sc, pieces)
                for iv in table_intervals(sc, ct, b):
                    n += 1
                    if not (iv[0] < iv[1] and contained(iv, X4)):
                        bad += 1
                        if len(fails) < 5:
                            fails.append({"ct": ct, "b": str(b), "next": nx, "iv": [str(iv[0]), str(iv[1])]})
    # SW = C1i (Q1) and C2f (Q2) with kappa = 1 on (d,b), 2 on (b,s)
    for b in grid:
        pieces = [(sc.d, b, 1), (b, sc.s, 2)]
        _, X4, _ = G.X_sets(sc, pieces)
        for iv in table_intervals(sc, "C1i", b) + table_intervals(sc, "C2f", b):
            n += 1
            if not (iv[0] < iv[1] and contained(iv, X4)):
                bad += 1
                fails.append({"ct": "SW", "b": str(b), "iv": [str(iv[0]), str(iv[1])]})
    return n, bad, fails


def main():
    out = {}
    ok = True
    for name, sc, NG in (("official", G.OFFICIAL, 24), ("alt", G.ALT, 24)):
        n1, b1, f1 = check_propG(sc, NG)
        n2, b2, f2 = check_table(sc, NG)
        out[name] = {"propG_checks": n1, "propG_fail": b1, "propG_examples": f1,
                     "table_checks": n2, "table_fail": b2, "table_examples": f2}
        print(f"{name}: Prop G' {n1} checks, {b1} failures; component table {n2} checks, {b2} failures")
        ok &= (b1 == 0 and b2 == 0)
    json.dump(out, open(os.path.join(HERE, "propG_check.json"), "w"), indent=1)
    print("PROPG", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
