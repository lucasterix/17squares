"""DISCOVERY: for the box lemma 'X12 < c' find, at point tilts of T2 (both signs), the smallest c in a list for which
the system {T2 cluster, X12 >= c} is certified infeasible."""
import sys, time
from fractions import Fraction as F
import fd_core as C, fd_bnb as B
cells = [(1, 2), (1, 3), (2, 3), (3, 2), (3, 3), (2, 1), (3, 1), (0, 2), (0, 3)]
cs = [F(x, 10000) for x in (21850, 21900, 21950, 22000)]
for m in [F(1, 128), F(1, 64), F(1, 32)]:
    for sg in (1, -1):
        best = None
        for c in cs:
            g = B.Gen(None, None, {2: C.Tilt(m, m, sg)}, {"aa"}, max_nodes=3000, cells=cells, ts=(2,), extra=[("X12", ">=", str(c))])
            try:
                g.run(); best = c; break
            except (ValueError, TimeoutError) as e:
                continue
        print("m2=%s sg=%d smallest certified c: %s" % (m, sg, None if best is None else float(best)), flush=True)
