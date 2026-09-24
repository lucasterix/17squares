"""DISCOVERY: pair of tilt intervals I0 x I1 (sign --)."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import atcbox as ab
from fractions import Fraction as Fr
a0, a1, b0, b1 = [Fr(x) for x in sys.argv[1:5]]
md = int(sys.argv[5]) if len(sys.argv) > 5 else 12
t0 = time.process_time()
TA = ab.Tree(ab.TI(a0, a1, -1), 5)
TB = TA if (a0, a1) == (b0, b1) else ab.Tree(ab.TI(b0, b1, -1), 5)
res = ab.refine_pair(TA, TB, md, log=(print if '-v' in sys.argv else None))
print(res[0], res[1], "kept", len(TA.kept), len(TB.kept), TA.stats, "%.1fs" % (time.process_time() - t0))
if res[0] == 'FAIL': print(res[2])
