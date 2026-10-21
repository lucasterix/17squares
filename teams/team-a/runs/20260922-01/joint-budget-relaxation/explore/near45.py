"""Fixed rational tilts near 45 degrees, interior cell (1,1): exact decision of the modelled system;
if feasible, evaluate the LP point with myR (all atoms)."""
import sys, time; sys.path.insert(0, '..')
from fractions import Fraction as Fr
import joint_lp as J
from point_check import check
J.LP = J.lp_feasible_fast
for m in [Fr(38,100), Fr(40,100), Fr(41,100), Fr(4135,10000), Fr(4142,10000), Fr(348,841)]:
    for s1,s2 in [(1,1),(1,-1)]:
        t0=time.time()
        res = check("const", 1, 1, m, s1, m, s2, verbose=False)
        if res is None:
            print("const 1 1 m=%s signs %+d %+d: infeasible (%.1fs)" % (m, s1, s2, time.time()-t0))
        else:
            z, bad, atoms = res
            print("const 1 1 m=%s signs %+d %+d: LP FEASIBLE; myR violated %d atoms, total %.3g (%.1fs)" % (m, s1, s2, len(bad), float(sum(b['excess'] for b in bad)), time.time()-t0))
            for b in bad[:6]: print("      ", b["name"], "%.3g" % float(b["excess"]))
