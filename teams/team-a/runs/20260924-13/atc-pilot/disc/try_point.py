"""DISCOVERY / validation: degenerate tilt interval [m0,m0] must reproduce TP POINT EXCLUDED (--)."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import atcbox as ab
from fractions import Fraction as Fr
mlo = Fr(sys.argv[1]) if len(sys.argv) > 1 else ab.M0
mhi = Fr(sys.argv[2]) if len(sys.argv) > 2 else ab.M0
md = int(sys.argv[3]) if len(sys.argv) > 3 else 12
t0 = time.process_time()
ti = ab.TI(mlo, mhi, -1)
print("kappa", float(ti.kappa), "f_lb", float(ti.f_lb), "Z", [(float(a), float(b)) for a, b in ti.Z], "verts", len(ti.verts))
tr = ab.Tree(ti, 5)
print("initial cover: kept %d refuted %d  (%.1fs)" % (len(tr.kept), len(tr.ref), time.process_time() - t0))
res = ab.refine_pair(tr, tr, md, log=print)
print(res[0], res[1], "kept", len(tr.kept), "ref", len(tr.ref), tr.stats, "%.1fs" % (time.process_time() - t0))
