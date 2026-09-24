"""anatomy_w1.py -- exact facts violated by the si-12 coupled witness AT ITS OWN core positions (Task 1).
Own code. Fractions only. Usage: /opt/homebrew/bin/python3 anatomy_w1.py"""
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from tslib import S, V
RUNS = os.path.dirname(os.path.dirname(HERE))
w = json.load(open(os.path.join(RUNS, "20260923-03", "c14r2-shards", "const12", "witness", "wit_12_c_0102-0102_mm.json")))
c = [Fr(x) for x in w['centres']]
cells = ['00','02','03','10','11','13','20','21','22','23','30','31','32','33']
C = {cl: (c[4 + 2*i], c[5 + 2*i]) for i, cl in enumerate(cells)}
E = Fr(1, 64)
def core_overlap(a, b):
    (xa, ya), (xb, yb) = C[a], C[b]
    ox = S - abs(xa - xb); oy = S - abs(ya - yb)
    return (ox, oy) if ox > 0 and oy > 0 else None
def s1_slack(a, b):
    (xa, ya), (xb, yb) = C[a], C[b]
    dx, dy = abs(xa - xb), abs(ya - yb)
    return max(dx + E*dy, dy + E*dx) - 1
n_overlap = 0
for i in range(len(cells)):
    for j in range(i+1, len(cells)):
        ov = core_overlap(cells[i], cells[j])
        if ov: n_overlap += 1; print("open cores %s,%s overlap: widths %.6f x %.6f" % (cells[i], cells[j], float(ov[0]), float(ov[1])))
viol = [(float(s1_slack(a, b)), a, b) for i, a in enumerate(cells) for b in cells[i+1:] if s1_slack(a, b) < 0]
viol.sort()
print("S1 (near-axis separation) violated on %d core pairs; worst %s" % (len(viol), viol[:3]))
print("junction pair (0,2)-(1,1) of the diagonal holes (0,1),(1,2): S1 slack %.6f" % float(s1_slack('02', '11')))
print("W1/W+ full-square wall insets: cores with q < iota or p < iota:", [cl for cl in cells if min(C[cl][0], C[cl][1]) - S/2 < (1 - S)/2])
