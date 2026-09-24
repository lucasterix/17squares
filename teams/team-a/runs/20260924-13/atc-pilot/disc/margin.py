"""DISCOVERY: after refinement to depth md, report the aggregate pair excess max_n (maxB n.z - minA n.z - c_n)
(float), per normal, and the extent of the kept region."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import atcbox as ab
from fractions import Fraction as Fr
a0, a1, b0, b1 = [Fr(x) for x in sys.argv[1:5]]
md = int(sys.argv[5])
TA = ab.Tree(ab.TI(a0, a1, -1), 5)
TB = TA if (a0, a1) == (b0, b1) else ab.Tree(ab.TI(b0, b1, -1), 5)
res = ab.refine_pair(TA, TB, md)
NC = ab.pair_normals(TA.ti, TB.ti)
for (n, c) in NC:
    nf = (float(n[0]), float(n[1]))
    mxB = max(max(nf[0]*b[0][0], nf[0]*b[0][1]) + max(nf[1]*b[1][0], nf[1]*b[1][1]) for b in (TB.boxf(x) for x in TB.kept))
    mnA = min(min(nf[0]*b[0][0], nf[0]*b[0][1]) + min(nf[1]*b[1][0], nf[1]*b[1][1]) for b in (TA.boxf(x) for x in TA.kept))
    print("n=(%.4f,%.4f) c=%.6f excess=%.6f" % (nf[0], nf[1], float(c), mxB - mnA - float(c)))
print(res[0], res[1], len(TA.kept), len(TB.kept))
