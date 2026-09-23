"""tri155.py -- discovery for si 155 decoupled triples containing the cell 1e220e11 twice:
fix those two tilts at the exact pair witness (m = 1828193/5120000, 497689/1280000) and scan
the centres of all F-domain boxes of the third cell (signs + + +); exact check by mwitness."""
import json, os, sys, itertools
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
from mwitness import run
si = 155
cr = json.load(open(os.path.join(HERE, "closure_report.json")))["per_structure"][str(si)]
A = (1, "e22", 0, "e11")
for k, m in enumerate(cr["open_decoupled_list"]):
    rs = [tuple(r) for r in m]
    if rs.count(A) < 2:
        continue
    third = [r for r in rs if r != A] or [A]
    t = third[0]
    order = [A, A, t] if rs.index(t) == 2 or t == A else None
    codes = [R.reg_code(r) for r in rs]
    idx = [i for i, r in enumerate(rs) if r == t][-1] if t != A else 2
    found = None
    for b in sorted(R.fleaves("m", si, t, 1), key=lambda b: -Q(b[1])):
        mt = (Q(b[0]) + Q(b[1])) / 2
        ms = []
        pw = [Q(1828193, 5120000), Q(497689, 1280000)]
        for i in range(3):
            ms.append(mt if i == idx else pw.pop(0))
        res = run(si, codes, [1, 1, 1], ms, False, nodes=6000)
        if res.get("EXACT_WITNESS"):
            found = res; break
    print(k, "+".join(codes), "WITNESS" if found else "none", flush=True)
    if found:
        json.dump(found, open(os.path.join(HERE, "witness", f"w155_tri_{k:02d}_ppp_decoupled.json"), "w"), indent=0)
