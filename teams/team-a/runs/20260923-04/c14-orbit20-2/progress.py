"""progress.py -- information only: fraction of the tilt domain [MMIN,MMAX]^2 covered by the certified boxes
of the (0101,0101) jobs, on the 128 x 128 grid of cells of side (MMAX-MMIN)/128 (all boxes are unions of
such cells, so the count is exact).  pp: H1H1_pp + H1H1_pp_ta with swaps; pm: H1H1_pm + H1H1_pm_ta and
their swapped images (label exchange + D, checked renaming DS)."""
import gzip
import json
import os
from fractions import Fraction as F

MMIN, MMAX = F(1, 128), F(41422, 100000)
G = 128
st = (MMAX - MMIN) / G


def cells(jobs, swap):
    S = set()
    for j in jobs:
        p = f"certs_tile/{j}.jsonl.gz"
        if not os.path.exists(p):
            continue
        with gzip.open(p, "rt") as fh:
            for line in fh:
                b = [(F(a), F(c)) for a, c in json.loads(line)["box"]]
                i0, i1 = int((b[0][0] - MMIN) / st), int((b[0][1] - MMIN) / st)
                j0, j1 = int((b[1][0] - MMIN) / st), int((b[1][1] - MMIN) / st)
                assert MMIN + i0 * st == b[0][0] and MMIN + j1 * st == b[1][1]
                for i in range(i0, i1):
                    for k in range(j0, j1):
                        S.add((i, k))
                        if swap:
                            S.add((k, i))
    return S


for name, jobs in (("pp", ["H1H1_pp", "H1H1_pp_ta"]), ("pm", ["H1H1_pm", "H1H1_pm_ta", "H1H1_pm_tb"])):
    S = cells(jobs, True)
    print(name, "covered cells", len(S), "of", G * G, "fraction %.4f" % (len(S) / G / G))
    rows = []
    for k in reversed(range(0, G, 4)):
        rows.append("".join("#" if all((i + a, k + b) in S for a in range(4) for b in range(4)) else
                            ("+" if any((i + a, k + b) in S for a in range(4) for b in range(4)) else ".") for i in range(0, G, 4)))
    print("\n".join(rows))
