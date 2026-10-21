"""xa_tp_poscontrol.py -- localized positive control for the auditor's TP search (xa_tp.py).

For each of the nine actual 16-square cross-pair packings (si 20, T0 in cell 0101, T1 in 0202), run the SAME
search code (xa_tp.cover / refuted / compatible / bisect and the same pruning loop) on the typing boxes
intersected with boxes of half-side 1/400 around the ACTUAL T centres, at the packing's own tilts and signs.
The actual pair is a point of the T-only model, so a sound search must end NOT EXCLUDED (depth limit 8,
bisection depth; bounded by design -- a longer localized run grows quadratically in the pair test).
Usage: /opt/homebrew/bin/python3 xa_tp_poscontrol.py  -> XA TP POSCONTROL PASS / FAIL
"""
import glob
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_tp as X  # noqa: E402
from xa_w14 import typing_box  # noqa: E402

RUNS = os.path.dirname(os.path.dirname(HERE))
R = Fr(1, 400)


def local_run(sh0, Z0, sh1, Z1, lines, start=2, maxdepth=8):
    A, _ = X.cover(sh0, Z0, start, lines)
    B, _ = X.cover(sh1, Z1, start, lines)
    while True:
        while True:
            A2 = [b for b in A if any(X.compatible(sh0, b[0], sh1, c[0]) for c in B)]
            B2 = [c for c in B if any(X.compatible(sh0, b[0], sh1, c[0]) for b in A2)]
            stable = len(A2) == len(A) and len(B2) == len(B)
            A, B = A2, B2
            if stable or not A or not B:
                break
        if not A or not B:
            return True
        if any(d >= maxdepth for (_, d) in A + B):
            return False
        nA, nB = [], []
        for (L, new, sh) in ((A, nA, sh0), (B, nB, sh1)):
            for (box, d) in L:
                for c in X.bisect(box):
                    if not X.refuted(sh, c, lines):
                        new.append((c, d + 1))
        A, B = nA, nB


def main():
    H = {(1, 1), (2, 2)}
    lines = X.lines_for(H)
    files = sorted(glob.glob(os.path.join(RUNS, "20260924-01", "c14-rev5-lemmas", "obstruction", "exact_*.json")) +
                   glob.glob(os.path.join(RUNS, "20260924-01", "adversary-rks1", "pack16", "*.json")))
    ok_all = True
    for f in files:
        w = json.load(open(f))
        shs, Zs = [], []
        for i, cell in enumerate(w['cells']):
            sh = X.Shape(Fr(w['m'][i]), w['signs'][i])
            Z = typing_box(H, sh.f, (0, cell[1]), (0, cell[3]))
            x, y = Fr(w['T'][i][0]), Fr(w['T'][i][1])
            Zl = (max(Z[0][0], x - R), min(Z[0][1], x + R), max(Z[1][0], y - R), min(Z[1][1], y + R))
            assert Zl[0] <= x <= Zl[1] and Zl[2] <= y <= Zl[3]
            shs.append(sh)
            Zs.append(Zl)
        excl = local_run(shs[0], Zs[0], shs[1], Zs[1], lines)
        print("%-28s localized search: %s (must be NOT EXCLUDED)" % (os.path.basename(f),
                                                                    "EXCLUDED" if excl else "NOT EXCLUDED"))
        ok_all &= not excl
    print("XA TP POSCONTROL PASS" if ok_all else "XA TP POSCONTROL FAIL")


if __name__ == "__main__":
    main()
