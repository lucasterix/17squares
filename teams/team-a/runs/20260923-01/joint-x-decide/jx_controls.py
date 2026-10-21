"""jx_controls.py -- mandatory controls for R AND X (exact, Fraction).

Controls (BRIEF task 5): PAIR-WITNESS (r=3, switch at (s+d)/2), N1 (r=3, kappa==1),
the s' witness (scale s' = 12303/12500, r=3, kappa==1), NCORE_r1 (r=1, kappa==3),
each evaluated with jx_geom.evaluate_RX; and the lengths |A_j cap X_4|, |A'_j cap Y_4|
(STRUCT section 4 margins).  Candidate data are read from the run-01 files at
commit 70ac1e4 (read-only).  Output: controls.json (summary).

Replay: /opt/homebrew/bin/python3 jx_controls.py
"""
import json, os
from fractions import Fraction as Fr
import jx_geom as G

HERE = os.path.dirname(os.path.abspath(__file__))
CANDS = os.path.join(HERE, "..", "..", "20260922-01", "core-row-geometry", "cands")


def load(name):
    c = json.load(open(os.path.join(CANDS, name)))
    sq = []
    for key in ("Q1", "Q2"):
        z = tuple(Fr(t) for t in c[key]["z"])
        u = tuple(Fr(t) for t in c[key]["u"])
        sq.append((z, u))
    return c, sq


def fat_iv(z, u, axis, gamma):
    f = G.fat_len(u, gamma)
    return (z[axis] - f / 2, z[axis] + f / 2)


def overlap_len(iv, sets):
    return sum(hi - lo for lo, hi in G.meet([iv], sets))


def run(name, fname, scale, r, pieces_fn):
    c, (sq1, sq2) = load(fname)
    sc = scale
    assert Fr(c["scale_s"]) == sc.s and int(c["r"]) == r
    pieces = pieces_fn(sc)
    atoms = G.evaluate_RX(sc, sq1, sq2, r, pieces)
    atomsR = [(n, v) for n, v in atoms if "Rfull" in n or "Rmiss" in n or "container" in n or "disjoint" in n]
    X3, X4, _ = G.X_sets(sc, pieces)
    Y4 = G.Y4_set(sc, r)
    gamma = 4 * sc.s + sc.d - 4
    ov = {}
    for j, (z, u) in enumerate((sq1, sq2), 1):
        ov[f"|A{j} cap X4|"] = overlap_len(fat_iv(z, u, 0, gamma), X4)
        ov[f"|A'{j} cap Y4|"] = overlap_len(fat_iv(z, u, 1, gamma), Y4)
    sRX = G.summary(atoms)
    sR = G.summary(atomsR)
    rec = {"name": name, "scale_s": str(sc.s), "r": r,
           "kappa": [(str(a), str(b), v) for a, b, v in pieces],
           "R_only": {"violated": sR["violated"], "max_excess": str(sR["max_excess"])},
           "R_and_X": {"atoms": sRX["atoms"], "violated": sRX["violated"],
                       "max_excess": str(sRX["max_excess"]), "max_excess_float": float(sRX["max_excess"]),
                       "worst": [(n, str(v), float(v)) for n, v in sRX["worst"]]},
           "fat_overlaps": {k: [str(v), float(v)] for k, v in ov.items()},
           "rejected": sRX["violated"] > 0}
    return rec


def main():
    O, A = G.OFFICIAL, G.ALT
    recs = [
        run("PAIR-WITNESS", "PAIRW_nop.json", O, 3,
            lambda sc: [(sc.d, (sc.s + sc.d) / 2, 1), ((sc.s + sc.d) / 2, sc.s, 2)]),
        run("N1", "N1_nop.json", O, 3, lambda sc: G.kappa_const(sc, 1)),
        run("s-prime witness (scale s')", "ALT_nop.json", A, 3, lambda sc: G.kappa_const(sc, 1)),
        run("NCORE_r1", "NCORE_r1.json", O, 1, lambda sc: G.kappa_const(sc, 3)),
    ]
    ok = all(r["rejected"] for r in recs)
    for r in recs:
        print(f"{r['name']:28s} R-viol={r['R_only']['violated']:2d}  RX-viol={r['R_and_X']['violated']:2d}"
              f"  max={r['R_and_X']['max_excess_float']:.3e}  rejected={r['rejected']}")
        for k, v in r["fat_overlaps"].items():
            if Fr(v[0]) > 0:
                print(f"      {k} = {v[0]} ({v[1]:.3e})")
    json.dump({"controls": recs, "all_rejected": ok}, open(os.path.join(HERE, "controls.json"), "w"), indent=1)
    print("ALL CONTROLS REJECTED BY R AND X:", ok)


if __name__ == "__main__":
    main()
