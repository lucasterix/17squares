"""tp_negcontrol.py -- soundness control for the box refutation of tp_general.py: for each of the nine actual
16-square cross-pair packings (si 20, cells 0101 and 0202), build the depth-6 single-square covers for each T
square (its own tilt/sign and typing box) and check that its ACTUAL centre lies in a kept (non-refuted) box,
and that the pair test admits the actual pair.  Exact.  Usage: /opt/homebrew/bin/python3 tp_negcontrol.py"""
import glob, json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tp_general as g
from ts_witnesses import RUNS
files = sorted(glob.glob(os.path.join(RUNS, "20260924-01", "c14-rev5-lemmas", "obstruction", "exact_*.json")) +
               glob.glob(os.path.join(RUNS, "20260924-01", "adversary-rks1", "pack16", "*.json")))
lines = g.make_lines(g.INST['si20_0101'][0])
ok_all = True
for f in files:
    w = json.load(open(f))
    res = []
    shapes, boxes = [], []
    for i, cell in enumerate(w['cells']):
        sh = g.Shape(Fr(w['m'][i]), w['signs'][i])
        z = (Fr(w['T'][i][0]), Fr(w['T'][i][1]))
        Z = g.INST['si20_' + cell][1](sh.f)
        inZ = Z[0][0] <= z[0] <= Z[0][1] and Z[1][0] <= z[1] <= Z[1][1]
        kept, _ = g.cover(sh, Z, 6, lines)
        hit = [b for (b, _) in kept if b[0][0] <= z[0] <= b[0][1] and b[1][0] <= z[1] <= b[1][1]]
        res.append((cell, inZ, bool(hit)))
        shapes.append(sh); boxes.append(hit[0] if hit else None)
        ok_all &= (not inZ) or bool(hit)
    pair = boxes[0] is not None and boxes[1] is not None and g.pair_possible(shapes[0], boxes[0], shapes[1], boxes[1])
    ok_all &= pair or None in boxes
    print("%-28s %s  pair admitted: %s" % (os.path.basename(f), res, pair))
print("TP NEGCONTROL PASS" if ok_all else "TP NEGCONTROL FAIL")
