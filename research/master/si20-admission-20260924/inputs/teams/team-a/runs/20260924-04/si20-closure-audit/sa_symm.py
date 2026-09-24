"""sa_symm.py -- si20-closure-audit (own code): the symmetry maps and coordinate ordering of the images.

Own derivation (REPORT.txt section 4):
  D (x,y)->(y,x):      sign -> -sign, cell (lx,ly) -> (ly,lx), tilt box kept;
  H (x,y)->(V-x,V-y):  sign kept, labels 1<->2 on both axes (B fixed), tilt box kept;
  S (two T squares):   exchange T0 and T1: cells, signs and the two box coordinates are exchanged;
  a word is applied right to left (DS = S first, then D).
For every derived job this script predicts the image header (holes, cells, signs) and the image box of
every record (in order) from the SOURCE job named in 'derived_from', and requires equality with the
file.  It also checks: sym01 (label exchange) is declared only for two squares of the same type; the
band / gap / phase maps of x -> V-x used for the transfer to the hole set {(1,2),(2,1)}.
Soundness of the images does NOT depend on this (each image record is kernel-verified under its own
header); this is the check that the images are the jobs the producer says they are.
Prints SA SYMM PASS."""
import gzip, json, os
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.abspath(os.path.join(HERE, "..", "..", "20260923-04", "c14-orbit20-2"))
V = Q(11689, 2500); s = Q(3937, 4000); d = V - 4 * s
SW = {"1": "2", "2": "1", "B": "B"}


def img(sym, cells, signs, boxes):
    cells, signs, boxes = list(cells), list(signs), [list(b) for b in boxes]
    for g in reversed(sym):
        if g == "D":
            cells = [c[2:] + c[:2] for c in cells]
            signs = [-x for x in signs]
        elif g == "H":
            cells = [c[0] + SW[c[1]] + c[2] + SW[c[3]] for c in cells]
        elif g == "S":
            assert len(cells) == 2
            cells, signs = cells[::-1], signs[::-1]
            boxes = [b[::-1] for b in boxes]
        else:
            raise ValueError(g)
    return cells, signs, boxes


def load(sub, j):
    h = json.load(open(os.path.join(PROD, sub, j + ".header.json")))
    with gzip.open(os.path.join(PROD, sub, j + ".jsonl.gz"), "rt") as fh:
        boxes = [json.loads(line)["box"] for line in fh]
    return h, boxes


def main():
    names = sorted(p[:-12] for p in os.listdir(os.path.join(PROD, "certs_derived")) if p.endswith(".header.json"))
    assert len(names) == 25
    rep = {}
    for j in names:
        h, boxes = load("certs_derived", j)
        src = h["derived_from"]["job"]; sym = h["derived_from"]["symmetry"]
        assert j == f"{src}__{sym}"
        hs, bs = load("certs_tile", src)
        assert h["holes"] == hs["holes"] == [[1, 1], [2, 2]]
        pc, pg, pb = img(sym, hs["cells"], hs["signs"], bs)
        assert h["cells"] == pc and h["signs"] == pg, (j, h["cells"], pc, h["signs"], pg)
        assert len(boxes) == len(pb) and all([list(map(Q, iv)) for iv in a] == [list(map(Q, iv)) for iv in b] for a, b in zip(boxes, pb)), j
        assert sorted(h["strong"]) == sorted(hs["strong"]), j
        rep[j] = {"source": src, "sym": sym, "cells": pc, "signs": pg, "records": len(boxes)}
    # sym01 only for two squares of the same type (computed and derived jobs)
    for sub in ("certs_tile", "certs_derived"):
        for p in os.listdir(os.path.join(PROD, sub)):
            if p.endswith(".header.json"):
                h = json.load(open(os.path.join(PROD, sub, p)))
                if h.get("sym01"):
                    assert len(h["cells"]) == 2 and h["cells"][0] == h["cells"][1] and h["signs"][0] == h["signs"][1], p
    # group predictions: which types are produced
    types = sorted({(tuple(v["cells"]), tuple(v["signs"])) for v in rep.values()})
    # x -> V - x maps (used for the transfer {(1,2),(2,1)} -> {(2,2),(1,1)})
    for k in range(4):
        assert V - (k * s + d) == (4 - k) * s and V - (k + 1) * s == (3 - k) * s + d        # C_k -> C_{3-k}
    for k in range(5):
        assert V - (k * s + d) == (4 - k) * s and V - k * s == (4 - k) * s + d              # G_k -> G_{4-k}
    # phase a in (d, s) -> a' = s + d - a in (d, s); probe a + ks -> a' + (3-k)s
    for a in (d + Q(1, 10 ** 6), (d + s) / 2, s - Q(1, 10 ** 6)):
        ap = s + d - a
        assert d < ap < s
        for k in range(4):
            assert V - (a + k * s) == ap + (3 - k) * s
    assert {(3 - k, l) for (k, l) in [(1, 2), (2, 1)]} == {(2, 2), (1, 1)}
    json.dump(rep, open(os.path.join(HERE, "out", "sa_symm.json"), "w"), indent=1)
    print("derived jobs checked:", len(rep), " image types:", types)
    print("SA SYMM PASS")


if __name__ == "__main__":
    main()
