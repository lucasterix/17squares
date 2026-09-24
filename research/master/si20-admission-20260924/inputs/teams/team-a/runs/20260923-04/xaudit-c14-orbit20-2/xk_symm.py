"""xk_symm.py -- auditor's check of the job identity of every renamed image (xaudit-c14-orbit20-2).

Soundness does not depend on this file: every image is re-verified from scratch by xk_verify.py under the
image header (cells, signs, strong) and its own record boxes.  This file checks that the image header and boxes
are what the claimed isometry predicts, so that the image job is the job claimed:
  D  (x,y)->(y,x):         cell (lx,ly) -> (ly,lx); sign -> -sign (a reflection reverses orientation); box unchanged
  H  (x,y)->(V-x,V-y):     labels 1<->2 on both axes (C_1 <-> C_2), B fixed; sign kept (a rotation); box unchanged
  S  relabel T0 <-> T1:    cells, signs and box coordinates exchanged
A word is applied right to left (DS = S first, then D).  Also prints, per pair type, the orientation used.
Usage: python3 xk_symm.py"""
import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.normpath(os.path.join(HERE, "..", "c14-orbit20-2"))
SW = {"1": "2", "2": "1", "B": "B"}


def img(sym, cells, signs, boxes):
    for g in reversed(sym):
        if g == "D":
            cells = [c[2] + c[3] + c[0] + c[1] for c in cells]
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


def boxes_of(base):
    with gzip.open(base + ".jsonl.gz", "rt") as fh:
        return [json.loads(line)["box"] for line in fh]


def main():
    dd = os.path.join(PROD, "certs_derived")
    n = 0
    for fn in sorted(os.listdir(dd)):
        if not fn.endswith(".header.json"):
            continue
        base = os.path.join(dd, fn[:-len(".header.json")])
        h = json.load(open(base + ".header.json"))
        src = h["derived_from"]["job"]
        sym = h["derived_from"]["symmetry"]
        sb = os.path.join(PROD, "certs_tile", src)
        sh = json.load(open(sb + ".header.json"))
        assert sh["holes"] == h["holes"] == [[1, 1], [2, 2]] and sorted(sh["strong"]) == sorted(h["strong"])
        c2, s2, b2 = img(sym, sh["cells"], sh["signs"], boxes_of(sb))
        ib = boxes_of(base)
        ok = (c2 == h["cells"] and s2 == h["signs"] and b2 == ib)
        print("%-18s = %-3s(%-11s)  src %s %s -> image %s %s  boxes %d  %s" % (
            os.path.basename(base), sym, src, sh["cells"], sh["signs"], h["cells"], h["signs"], len(ib),
            "MATCH" if ok else "MISMATCH"))
        assert ok
        n += 1
    print("XK SYMM PASS:", n, "derived jobs have exactly the predicted image cells, signs and boxes")


if __name__ == "__main__":
    main()
